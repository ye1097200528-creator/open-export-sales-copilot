import pytest

from export_sales_copilot.core.workflow import SalesCopilotWorkflow
from export_sales_copilot.modules.lead_intake import LeadIntake


@pytest.fixture
def lead():
    return LeadIntake().ingest(
        {
            "lead_id": "lead-test-001",
            "contact_id": "contact-test-001",
            "name": "Jamie Example",
            "company": "Example Industrial Co",
            "email": "jamie@example.invalid",
            "phone": "+1 202 555 0199",
            "region": "Test Region",
            "source": "fixture",
            "need": "a sample sourcing overview",
            "notes": "synthetic test data",
            "consent": True,
            "tags": ("synthetic",),
        }
    )


@pytest.fixture
def prepared(lead):
    return SalesCopilotWorkflow().prepare(lead)
