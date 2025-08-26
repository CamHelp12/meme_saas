from flask import Flask, request, jsonify, render_template
import os, random, stripe

app = Flask(__name__)

stripe.api_key = os.environ.get("STRIPE_SECRET_KEY")
PRICE_ID = os.environ.get("STRIPE_PRICE_ID")

USERS = {}
MEME_TEMPLATES = ["1bij", "26am", "1otk96"]

@app.route('/')
def home():
    return render_template("index.html")

@app.route('/generate', methods=['POST'])
def generate_meme():
    email = request.json.get("email")
    top_text = request.json.get("top_text","")
    bottom_text = request.json.get("bottom_text","")
    if email not in USERS or USERS[email]["credits"] <= 0:
        return jsonify({"error":"Insufficient credits"}),403
    USERS[email]["credits"] -=1
    template_id = random.choice(MEME_TEMPLATES)
    meme_url = f"https://api.imgflip.com/caption_image?template_id={template_id}&username=demo&password=demo&text0={top_text}&text1={bottom_text}"
    return jsonify({"meme_url":meme_url,"remaining_credits":USERS[email]["credits"]})

@app.route('/create-checkout-session', methods=['POST'])
def create_checkout_session():
    data = request.json
    email = data.get("email")
    if email not in USERS:
        USERS[email] = {"credits":0}
    try:
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{'price':PRICE_ID,'quantity':1}],
            mode='payment',
            success_url=f"{data.get('success_url')}?session_id={{CHECKOUT_SESSION_ID}}&email={email}",
            cancel_url=data.get('cancel_url')
        )
        return jsonify({'url':session.url})
    except Exception as e:
        return jsonify(error=str(e)),403

@app.route('/update-credits', methods=['POST'])
def update_credits():
    email = request.json.get("email")
    credits = int(request.json.get("credits",5))
    if email not in USERS:
        USERS[email] = {"credits":0}
    USERS[email]["credits"] += credits
    return jsonify({"message":f"Added {credits} credits","total_credits":USERS[email]["credits"]})

if __name__=="__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT",5000)))
