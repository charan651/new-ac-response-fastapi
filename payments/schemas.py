from pydantic import BaseModel, ConfigDict

class CreatePaymentRequest(BaseModel):
    request_id: int
    amount: float

    model_config = ConfigDict(from_attributes=True)
