# Architecture

```mermaid
flowchart LR
  A["Public / synthetic data"] --> B["Ingestion & validation"]
  B --> C["Canonical CSV / PostgreSQL"]
  C --> D["Feature pipelines"]
  D --> E["Model comparison & registry"]
  C --> F["Analytics domains"]
  C --> G["Forecast validation"]
  E --> H["FastAPI"]
  F --> I["Streamlit command centre"]
  G --> H
  G --> I
  F --> J["PDF / Excel / CSV reports"]
  H --> K["Governed consumers"]
```

The implementation is modular by domain, while all delivery channels use the same
canonical tables and services. Imports do not establish database connections. Synthetic
bootstrap data keeps every module demonstrable without external licences.

## Security and privacy boundary

The repository contains no protected health information. Production adaptation requires
identity, least privilege, encryption, consent/lawful-basis controls, audit trails,
retention policy, data lineage, privacy review, and clinical safety governance.

