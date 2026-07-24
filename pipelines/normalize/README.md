# Pipeline stage: normalize

Parse + normalize raw documents into canonical `LegalDocument`s, validate them,
and run the privacy scan before indexing (spec sections 5 & 13 Phase 5).

Code: `legal_pipelines.normalize` (`normalize.process`), `legal_pipelines.privacy`.
