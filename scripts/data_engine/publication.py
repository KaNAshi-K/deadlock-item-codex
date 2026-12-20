"""Publication boundary: real datasets are not cleared for release."""
class PublicationBlocked(ValueError):
    pass

def require_demo_publication(kind):
    # Separate from rank_builds' statistical qualification flag. No real-data
    # publication path is enabled until independent rights and methodology review.
    if kind != 'synthetic':
        raise PublicationBlocked('Real-data publication is not qualified')
