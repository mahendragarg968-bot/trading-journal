from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///trades.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ---------------- MODEL ----------------
class Trade(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    symbol = db.Column(db.String(50))
    direction = db.Column(db.String(10))

    quantity = db.Column(db.Integer)
    psychology = db.Column(db.String(200))

    entry = db.Column(db.Float)
    exit = db.Column(db.Float)

    pnl = db.Column(db.Float)

# ---------------- HOME ----------------
@app.route('/')
def index():
    trades = Trade.query.order_by(Trade.id.desc()).all()
    return render_template('index.html', trades=trades)

# ---------------- ADD / EDIT TRADE ----------------
@app.route('/add', methods=['POST'])
def add_trade():

    trade_id = request.form.get('id')

    if trade_id:
        trade = Trade.query.get(int(trade_id))
    else:
        trade = Trade()

    trade.symbol = request.form['symbol']
    trade.direction = request.form['direction']
    trade.quantity = int(request.form['quantity'])
    trade.entry = float(request.form['entry'])
    trade.exit = float(request.form['exit'])
    trade.psychology = request.form['psychology']

    # PnL CALCULATION
    if trade.direction == "BUY":
        trade.pnl = (trade.exit - trade.entry) * trade.quantity
    else:
        trade.pnl = (trade.entry - trade.exit) * trade.quantity

    db.session.add(trade)
    db.session.commit()

    return redirect('/')

# ---------------- DELETE TRADE ----------------
@app.route('/delete/<int:id>')
def delete(id):
    trade = Trade.query.get_or_404(id)
    db.session.delete(trade)
    db.session.commit()
    return redirect('/')

# ---------------- 📊 DASHBOARD ROUTE (STEP 2) ----------------
@app.route('/dashboard')
def dashboard():
    trades = Trade.query.all()

    total_trades = len(trades)
    wins = 0
    losses = 0
    total_pnl = 0

    for t in trades:
        total_pnl += t.pnl
        if t.pnl > 0:
            wins += 1
        else:
            losses += 1

    win_rate = (wins / total_trades * 100) if total_trades > 0 else 0

    return render_template(
        "dashboard.html",
        total_trades=total_trades,
        wins=wins,
        losses=losses,
        total_pnl=total_pnl,
        win_rate=win_rate
    )

# ---------------- SIMPLE STATS (OPTIONAL) ----------------
@app.route('/stats')
def stats():
    trades = Trade.query.all()

    wins = len([t for t in trades if t.pnl > 0])
    losses = len([t for t in trades if t.pnl <= 0])
    total = wins + losses

    winrate = (wins / total * 100) if total > 0 else 0

    return f"""
    <h2>📊 Stats</h2>
    <h3>Wins: {wins}</h3>
    <h3>Losses: {losses}</h3>
    <h3>Win Rate: {winrate:.2f}%</h3>
    """

# ---------------- RUN APP ----------------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()

    app.run(debug=True)