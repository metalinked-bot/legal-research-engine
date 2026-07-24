# Pipeline stage: versioning

Maintain point-in-time version chains. Never overwrite an old version; link new
versions via `supersedes_document_id` with distinct effective dates so current
and historical law are never conflated (spec sections 6 & 3.F).

Code: `legal_pipelines.versioning` (`versioning.record_version`).
