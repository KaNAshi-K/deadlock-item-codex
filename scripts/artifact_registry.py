"""Explicit reviewed artifact paths, content hashes and provenance declarations.

Registry membership does not establish legal permission. Changes require owner review.
"""
ARTIFACTS = {'.github/workflows/hero-preview-linux.yml': {'kind': 'project-configuration',
                                              'origin': 'reviewed workflow configuration',
                                              'sha256': '421e6f04850615879bcf60e782b66eb35733bd3bf7d68dd34614d2bb30873c9d'},
 'analytics-preview/demo.json': {'kind': 'synthetic',
                                 'origin': 'scripts/generate_analytics_demo.py',
                                 'sha256': '0a47211bf069291125f08982a9c4f1d85aa0f0235eea7170ebeb3da88d1ce004'},
 'counter-advisor/guides.json': {'kind': 'existing-unqualified',
                                 'origin': 'existing repository artifact; permission is not established by this '
                                           'registry',
                                 'sha256': 'a8cab5cc44347f7869fc3b72776afb89c4dfe11f3ec51f5beba40c3b4270a411'},
 'data/raw.json': {'kind': 'existing-unqualified',
                   'origin': 'existing repository artifact; permission is not established by this registry',
                   'sha256': '82694abe4fb881bff933a31107685e6c90af29936c46fded1726715fe5ddbde5'},
 'data/summaries.txt': {'kind': 'project-editorial',
                        'origin': 'existing author-created summaries; rights review remains open',
                        'sha256': '04f1489acd83f1ec4ad8ff9e80b7fe828fd4e2158bd2030b3f1c211bde17e5f4'},
 'docs-dev/examples/synthetic-report.json': {'kind': 'synthetic',
                                             'origin': 'project synthetic fixture; owner review required',
                                             'sha256': '16b31313cfa9d3fb0c098bbc449be06a90f4b1dbade0f80732fc6d5dec3f1979'},
 'docs-dev/examples/synthetic-report.txt': {'kind': 'synthetic',
                                            'origin': 'project synthetic fixture; owner review required',
                                            'sha256': 'c4b40f79f15d1bb78cc9a70fe650eaf4352a6c1b2ca80c712063f4c94ff555d5'},
 'docs-dev/examples/synthetic-snapshot.json': {'kind': 'synthetic',
                                               'origin': 'synthetic snapshot with three real hero names and IDs; owner '
                                                         'review required',
                                               'sha256': '9b86aa0646328826eb68822287ac720bf168a601c507441d4a6d18760bab4c35'},
 'docs-dev/qualification-evidence.json': {'kind': 'existing-unqualified',
                                          'origin': 'existing repository artifact; permission is not established by '
                                                    'this registry',
                                          'sha256': '060bf2aad3ae8cfa6345b1da283cbb80e8da304d7585f8c8ccf4e4c1062e1f92'},
 'docs-dev/screenshots/advanced-lab-desktop.png': {'kind': 'existing-unqualified',
                                                   'origin': 'existing repository artifact; permission is not '
                                                             'established by this registry',
                                                   'sha256': '41223bbd40cfc8a4f81f168e1884d6daf533a3d4db0eaca1ed97cda0fcda0189'},
 'docs-dev/screenshots/advanced-lab-mobile.png': {'kind': 'existing-unqualified',
                                                  'origin': 'existing repository artifact; permission is not '
                                                            'established by this registry',
                                                  'sha256': '0f0a7c4c29986cf395f0069f43e0a6de3cd1d49fee4a1496c98ca673c82bc653'},
 'docs-dev/screenshots/build-lab-desktop.png': {'kind': 'existing-unqualified',
                                                'origin': 'existing repository artifact; permission is not established '
                                                          'by this registry',
                                                'sha256': '0f76c5ad69c7486f708e5dd354a9ba1ea41baa05f1ce0590820fdbd8df3287ea'},
 'docs-dev/screenshots/build-lab-mobile.png': {'kind': 'existing-unqualified',
                                               'origin': 'existing repository artifact; permission is not established '
                                                         'by this registry',
                                               'sha256': 'b0a74dc5c45b9d36a6313674e7bd2b31209cd090e2b7335d6bddcf64a9c8b0ec'},
 'docs-dev/screenshots/hero-desktop.png': {'kind': 'existing-unqualified',
                                           'origin': 'existing repository artifact; permission is not established by '
                                                     'this registry',
                                           'sha256': '7fb418f6c8bb015483b54c46e0dc674746a55b7d0afc11956ea280d980fe231c'},
 'docs-dev/screenshots/hero-mobile.png': {'kind': 'existing-unqualified',
                                          'origin': 'existing repository artifact; permission is not established by '
                                                    'this registry',
                                          'sha256': 'bb66aee63737bae95f205338c0e9a4c6a691f39d23a5ae9c2320184b9eea93b1'},
 'docs-dev/screenshots/sharing-desktop.png': {'kind': 'existing-unqualified',
                                              'origin': 'existing repository artifact; permission is not established '
                                                        'by this registry',
                                              'sha256': '7105c886812b21d3549f303b227a3faf191b479cb01ac5e800a26b68434937c3'},
 'docs-dev/screenshots/sharing-mobile.png': {'kind': 'existing-unqualified',
                                             'origin': 'existing repository artifact; permission is not established by '
                                                       'this registry',
                                             'sha256': 'f81223f50f6ec8a8fc8ccf2492dbb2ecf091a382dbfe2c4040f0b6dd6bf299a7'},
 'docs/items.json': {'kind': 'existing-unqualified',
                     'origin': 'existing repository artifact; permission is not established by this registry',
                     'sha256': '9ad46f8b4b6c3591516a5689626f8c917e9d6d9d86742fd1db7f2044f9eac898'},
 'hero-preview/heroes.json': {'kind': 'synthetic',
                              'origin': 'scripts/create_hero_preview.py',
                              'sha256': '07c4d1a7e75fb665e2da730e4cc42549836f8984ca56db8588430d3786b0e449'},
 'meta-preview/demo.json': {'kind': 'synthetic',
                            'origin': 'scripts/generate_meta_demo.py',
                            'sha256': 'd11b231827dee5302b8cfa024dc12156f76c32e0a2aa2cd797fc7d6f033f717f'},
 'tests/fixtures/hero_demo.json': {'kind': 'synthetic',
                                   'origin': 'project synthetic fixture; owner review required',
                                   'sha256': 'b3d7c4badde5145171e962652a6069e37a4b9aac69a1ae36f1f6ccb7cd3ba5cc'},
 'tests/fixtures/synthetic_engine.json': {'kind': 'synthetic',
                                          'origin': 'project synthetic fixture; owner review required',
                                          'sha256': 'cf165f870f798476186c83c7b480ba69d3abe3c9756511fb1fce4e0c4a492824'}}
