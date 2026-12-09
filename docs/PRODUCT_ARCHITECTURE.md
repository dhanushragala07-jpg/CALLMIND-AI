# CALLMIND AI — Product Architecture (v1)

## Product direction

CALLMIND AI is a configurable, multi-business AI receptionist platform.

A business administrator can either:
- Choose a predefined business category (for example, computer repair, restaurant, healthcare, education or real estate), or
- Choose a custom business setup and define the business workflow themselves.

The platform uses one shared application and AI engine. Each business receives its own isolated configuration, conversations and customer records.

## Product principles

1. **Admin-configured:** The administrator controls the business category, assistant identity, services, questions, required fields, working hours, supported languages and escalation rules.
2. **Reusable engine:** Do not create a separate codebase or hard-coded AI agent for every industry. Load the relevant business configuration for each conversation.
3. **Tenant isolation:** Every tenant-owned record is associated with a business ID. The backend must enforce access control on every read and write; hiding data in the frontend is not sufficient.
4. **Action honesty:** The model may suggest an action, but Python services execute it. The assistant must not claim that a booking, notification, database write or other operation succeeded until the service confirms success.
5. **Human oversight:** Businesses can define when a conversation must be handed to a human.
6. **Privacy by design:** Collect only necessary information, protect credentials and customer data, provide retention/deletion controls, and disclose AI use where required.

## High-level architecture

```text
Business Admin / Customer
          |
          v
     Web Application
          |
          v
   FastAPI Application
    |       |       |
    v       v       v
 Auth   Tenant &   Conversation
        Config     Orchestrator
                    |
                    v
              AI Provider Layer
             (Ollama locally first)
                    |
                    v
             Validated Tool Layer
          /          |           \
         v           v            v
   Customer Data  Appointments  Human Handoff
          \          |           /
                    v
                  MySQL
```

The current local prototype uses Ollama with Qwen 2.5 3B. The existing GitHub MVP currently has a separate OpenAI-compatible provider and SQLite persistence. These implementations will be reconciled deliberately in later development; do not assume the local prototype has already replaced the GitHub backend.

## Administrator onboarding

1. Register and sign in.
2. Create a business profile.
3. Select a predefined category or choose custom configuration.
4. Configure the assistant name, tone, languages and business instructions.
5. Select services and define the questions/fields to collect.
6. Configure operating hours, appointment rules and human escalation.
7. Test the assistant in a preview conversation.
8. Activate the receptionist.

Predefined categories are templates, not rigid limits. An administrator can customize the template after selecting it.

## Configuration model

A business configuration should be data-driven. A conceptual example:

```json
{
  "business_type": "computer_repair",
  "assistant_name": "Alex",
  "languages": ["en"],
  "services": ["diagnostics", "repair"],
  "required_fields": [
    "customer_name",
    "phone",
    "device_type",
    "device_model",
    "problem_description"
  ],
  "appointment_enabled": true,
  "human_handoff_enabled": true
}
```

This is a design example, not an implemented API contract. Custom questions should support labels, field types, required/optional status, validation rules and ordering. Avoid allowing arbitrary executable code in administrator configuration.

## Planned data model

Initial relational entities:

- `users`: administrator and staff identities.
- `businesses`: tenant/business profile and ownership.
- `business_members`: user-to-business membership and roles.
- `business_categories`: predefined category templates.
- `receptionist_configs`: active configuration/version for each business.
- `custom_questions`: administrator-defined intake fields.
- `customers`: customer contact profiles scoped to a business.
- `conversations`: conversation metadata, channel and business ownership.
- `messages`: conversation messages.
- `appointments`: booking requests and confirmed appointments.
- `collected_data`: structured answers associated with a conversation/customer.

All tenant-owned tables must carry a business scope directly or through a rigorously enforced parent relationship. Every query must verify that the authenticated user belongs to the requested business. Use database constraints and indexes for tenant-scoped relationships.

## AI conversation and action flow

1. Resolve the authenticated business and load its active configuration.
2. Start or resume a conversation scoped to that business.
3. Pass only the relevant configuration and conversation context to the model.
4. Ask for missing required information one question at a time.
5. Validate structured values in Python (for example, phone numbers and dates).
6. Ask the customer to confirm important details before submission.
7. Execute approved operations through backend services/tools.
8. Report success only after the service returns a successful result.
9. Escalate to a human when configured or when the request is outside the assistant's authority.

The model is not the database, scheduler or source of truth. Backend services own those operations.

## Proposed technology

| Layer | Initial choice |
|---|---|
| Local model runtime | Ollama |
| Initial local model | Qwen 2.5 3B |
| Backend/API | Python, FastAPI, Pydantic |
| Database target | MySQL |
| ORM | SQLAlchemy |
| Frontend | HTML, CSS and JavaScript initially |
| Voice and telephony | Integrate after the text workflow is reliable |

The repository currently contains an MVP using SQLite and a Twilio webhook foundation. The migration to MySQL and the local Ollama provider is planned work, not yet completed.

## Development phases

1. Stabilize the current local Ollama + Python prototype.
2. Create a clean FastAPI backend and provider interface for Ollama.
3. Implement business configuration and structured intake with validation.
4. Add MySQL models and migrations.
5. Add authentication, business membership and tenant isolation.
6. Build administrator onboarding, configuration and testing dashboard.
7. Build customer-facing text interaction and human handoff.
8. Add voice, telephony, monitoring and deployment hardening.

## Security and launch requirements

Before real businesses or callers use the service:
- Require authentication and role-based authorization.
- Enforce tenant isolation in backend queries and tests.
- Keep secrets in environment variables or a secrets manager; never commit `.env` files or API keys.
- Validate and limit incoming payloads and tool arguments.
- Add rate limits, audit logs, backups and monitoring.
- Define consent, privacy notice, retention and deletion workflows.
- Protect voice webhooks with provider signature validation.
- Test failure paths; never claim external actions succeeded without confirmation.
