from tasks.tasks import normalized_amount, payment_payload
def test_amount(): assert normalized_amount('12.345')==12.35
def test_payload(): assert payment_payload('m1',10,'usd')['currency']=='USD'
