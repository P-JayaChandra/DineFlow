# Implementation notes and current boundaries

## Included in this build
- React operations dashboard with interactive local demo data.
- Django models for core hotel, restaurant, menu, order, kitchen, inventory,
  billing, room-service, feedback and prediction records.
- Django REST endpoints for health, dashboard, menu, tables, orders,
  inventory, analytics and local AI baseline functions.
- Order transition service and recipe-based ingredient consumption service.
- Local baseline AI functions with explicit method labels.

## Not yet production-complete
- The frontend demo currently uses in-memory sample data and is not yet wired to every backend endpoint.
- Payment capture is not integrated; payment records are internal bookkeeping only.
- Authentication UI, full permission enforcement, WebSockets, supplier workflows,
  complete invoice generation and production-grade multi-tenant isolation require further implementation.
- Demand forecast and sentiment methods are baselines, not validated production ML models.

## No external API keys
No OpenAI, Gemini, payment gateway, SMS, maps, or external AI API is required to run the included demo.
The frontend uses a Google Fonts stylesheet for typography; remove the @import in styles.css for fully offline operation.
