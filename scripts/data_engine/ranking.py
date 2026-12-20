"""Deterministic descriptive rankings over a single explicitly qualified cohort."""
import math
from .validation import SchemaError, positive_id, text, utc, validate_stats


def rank_builds(rows, *, hero_id, start, end, badge_min, source, as_of, min_matches, max_age_seconds, qualified=False):
    """Return rankings, exclusions and provenance; never infer revisions, patch or coverage."""
    positive_id(hero_id, 'hero id')
    text(source, 'cohort source')
    start_dt, end_dt, now = utc(start, 'start'), utc(end, 'end'), utc(as_of, 'as of')
    if start_dt >= end_dt or end_dt > now:
        raise SchemaError('invalid observation window')
    if isinstance(min_matches, bool) or not isinstance(min_matches, int) or min_matches < 1:
        raise SchemaError('min_matches must be positive')
    if isinstance(max_age_seconds, bool) or not isinstance(max_age_seconds, int) or max_age_seconds < 0:
        raise SchemaError('invalid freshness limit')
    if badge_min is not None and (isinstance(badge_min, bool) or not isinstance(badge_min, int) or not 0 <= badge_min <= 116):
        raise SchemaError('invalid match-average badge filter')
    if not isinstance(rows, list) or not isinstance(qualified, bool):
        raise SchemaError('invalid records or qualification')
    accepted, rejected, seen, conflicts = [], {}, {}, set()
    def reject(reason): rejected[reason] = rejected.get(reason, 0) + 1
    for row in rows:
        try:
            if not isinstance(row, dict): raise SchemaError('invalid row')
            positive_id(row.get('hero_id'), 'hero id'); positive_id(row.get('build_id'), 'build id')
            validate_stats(row)
            if isinstance(row.get('sample_size'), bool) or row.get('sample_size') != row['matches']: raise SchemaError('sample mismatch')
            window = row['observation_window']
            if 'match_average_badge_min' not in row: raise SchemaError('missing badge filter')
            if utc(window['start_utc'], 'start') != start_dt or utc(window['end_utc'], 'end') != end_dt or row.get('match_average_badge_min') != badge_min or row['hero_id'] != hero_id:
                reject('different cohort'); continue
            row_source = text(row.get('source'), 'source')
            if row_source != source: reject('different cohort'); continue
            retrieved = utc(row.get('retrieved_at_utc'), 'retrieved')
            if retrieved < end_dt or retrieved > now: raise SchemaError('invalid retrieval time')
            key = row['build_id']
            identity = (row['wins'], row['losses'], row['matches'], row_source, retrieved, row.get('revision'), row.get('patch'))
            if key in seen:
                if seen[key][0] != identity: conflicts.add(key)
                reject('duplicate'); continue
            seen[key] = (identity, row)
        except (SchemaError, KeyError, TypeError, AttributeError):
            reject('malformed'); continue
    for key in sorted(seen):
        _, row = seen[key]
        if key in conflicts: reject('conflicting build'); continue
        if not qualified: reject('unqualified'); continue
        if (now - end_dt).total_seconds() > max_age_seconds or (now - utc(row['retrieved_at_utc'], 'retrieved')).total_seconds() > max_age_seconds: reject('stale'); continue
        n = row['matches']
        if n < min_matches: reject('insufficient sample'); continue
        p = row['wins'] / n
        z = 1.959963984540054
        lower = (p + z*z/(2*n) - z*math.sqrt((p*(1-p)+z*z/(4*n))/n))/(1+z*z/n)
        accepted.append({'build_id': key, 'hero_id': hero_id, 'wins': row['wins'], 'losses': row['losses'], 'matches': n, 'observed_win_rate': p, 'adjusted_score': max(0.0, lower), 'source': row['source'], 'retrieved_at_utc': row['retrieved_at_utc'], 'revision': row.get('revision'), 'patch': row.get('patch')})
    return {'cohort': {'hero_id': hero_id, 'source': source, 'start_utc': start, 'end_utc': end, 'match_average_badge_min': badge_min, 'as_of_utc': as_of, 'min_matches': min_matches, 'max_age_seconds': max_age_seconds}, 'qualification': qualified, 'coverage': None, 'exclusions': dict(sorted(rejected.items())), 'popularity': sorted(accepted, key=lambda x: (-x['matches'], x['build_id'])), 'observed_win_rate': sorted(accepted, key=lambda x: (-x['observed_win_rate'], -x['matches'], x['build_id'])), 'adjusted': sorted(accepted, key=lambda x: (-x['adjusted_score'], -x['matches'], x['build_id']))}
