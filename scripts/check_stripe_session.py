from payments.service import create_checkout_session
import stripe, os

print('STRIPE_API_KEY', os.getenv('STRIPE_SECRET_KEY') or 'not set in env')
# create a session for $50 => 5000 cents
sess = create_checkout_session(999, 5000)
print('created session id, url:', getattr(sess,'id',None), getattr(sess,'url',None))
# retrieve via stripe if real key
try:
    s = stripe.checkout.Session.retrieve(sess.id)
    print('retrieved amount_total:', getattr(s,'amount_total', None))
    s2 = stripe.checkout.Session.retrieve(sess.id, expand=['line_items'])
    print('expanded line_items:', s2.line_items)
except Exception as e:
    print('stripe retrieve failed:', e)
