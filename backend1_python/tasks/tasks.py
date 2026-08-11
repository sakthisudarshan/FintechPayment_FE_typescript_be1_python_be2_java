def normalized_amount(value):
 amount=round(float(value),2)
 if amount<=0: raise ValueError('amount must be positive')
 return amount
def payment_payload(merchant_id,amount,currency): return {'merchant_id':merchant_id,'amount':normalized_amount(amount),'currency':(currency or 'USD').upper()}
