# Commerce Ops Lab data boundary

This lab contains a synthetic Shopify-shaped draft payload for demonstrations and schema experiments.

- It is not a core sales record and must not be merged into core business data.
- It contains no real customer, account, order, product, or credential.
- It has no network target and cannot create an order.
- Any future connector must require separate configuration, explicit human approval, and a fresh privacy review.

The core workflow may refer to this lab only by a generic mock action. The lab must not read core CRM, inbox, or social data.
