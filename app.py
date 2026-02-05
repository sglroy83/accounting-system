from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
from decimal import Decimal
import os
from functools import wraps

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///accounting.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ==================== DATABASE MODELS ====================

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    company_name = db.Column(db.String(200))
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Client(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(120))
    phone = db.Column(db.String(50))
    address = db.Column(db.Text)
    tax_id = db.Column(db.String(50))
    notes = db.Column(db.Text)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Account(db.Model):
    """Chart of Accounts - all accounts in the system"""
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(200), nullable=False)
    type = db.Column(db.String(50), nullable=False)  # Asset, Liability, Equity, Revenue, Expense
    subtype = db.Column(db.String(50))  # Cash, Bank, Accounts Receivable, etc.
    description = db.Column(db.Text)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class JournalEntry(db.Model):
    """Journal entries for double-entry bookkeeping"""
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    reference = db.Column(db.String(100))
    description = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Transaction(db.Model):
    """Individual debit/credit lines for journal entries"""
    id = db.Column(db.Integer, primary_key=True)
    journal_entry_id = db.Column(db.Integer, db.ForeignKey('journal_entry.id'), nullable=False)
    account_id = db.Column(db.Integer, db.ForeignKey('account.id'), nullable=False)
    debit = db.Column(db.Numeric(15, 2), default=0)
    credit = db.Column(db.Numeric(15, 2), default=0)
    
    journal_entry = db.relationship('JournalEntry', backref='transactions')
    account = db.relationship('Account', backref='transactions')


class Invoice(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    invoice_number = db.Column(db.String(50), unique=True, nullable=False)
    client_id = db.Column(db.Integer, db.ForeignKey('client.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    due_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default='draft')  # draft, sent, paid, overdue, cancelled
    subtotal = db.Column(db.Numeric(15, 2), default=0)
    tax_rate = db.Column(db.Numeric(5, 2), default=0)
    tax_amount = db.Column(db.Numeric(15, 2), default=0)
    total = db.Column(db.Numeric(15, 2), default=0)
    notes = db.Column(db.Text)
    terms = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    client = db.relationship('Client', backref='invoices')


class InvoiceItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    invoice_id = db.Column(db.Integer, db.ForeignKey('invoice.id'), nullable=False)
    description = db.Column(db.String(500), nullable=False)
    quantity = db.Column(db.Numeric(10, 2), default=1)
    unit_price = db.Column(db.Numeric(15, 2), nullable=False)
    amount = db.Column(db.Numeric(15, 2), nullable=False)
    
    invoice = db.relationship('Invoice', backref='items')


class Payment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    invoice_id = db.Column(db.Integer, db.ForeignKey('invoice.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    amount = db.Column(db.Numeric(15, 2), nullable=False)
    method = db.Column(db.String(50))  # cash, check, bank transfer, credit card, etc.
    reference = db.Column(db.String(100))
    notes = db.Column(db.Text)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    invoice = db.relationship('Invoice', backref='payments')


# ==================== HELPER FUNCTIONS ====================

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


def create_default_accounts(user_id):
    """Create default chart of accounts for a new user"""
    default_accounts = [
        # Assets
        ('1000', 'Cash', 'Asset', 'Cash'),
        ('1010', 'Bank Account', 'Asset', 'Bank'),
        ('1200', 'Accounts Receivable', 'Asset', 'Current Asset'),
        ('1500', 'Equipment', 'Asset', 'Fixed Asset'),
        
        # Liabilities
        ('2000', 'Accounts Payable', 'Liability', 'Current Liability'),
        ('2100', 'Credit Card', 'Liability', 'Current Liability'),
        ('2500', 'Long-term Debt', 'Liability', 'Long-term Liability'),
        
        # Equity
        ('3000', 'Owner\'s Equity', 'Equity', 'Equity'),
        ('3100', 'Retained Earnings', 'Equity', 'Equity'),
        
        # Revenue
        ('4000', 'Advertising Revenue', 'Revenue', 'Operating Revenue'),
        ('4100', 'Consulting Revenue', 'Revenue', 'Operating Revenue'),
        ('4900', 'Other Revenue', 'Revenue', 'Other Revenue'),
        
        # Expenses
        ('5000', 'Media Buying Costs', 'Expense', 'Cost of Sales'),
        ('6000', 'Salaries & Wages', 'Expense', 'Operating Expense'),
        ('6100', 'Rent', 'Expense', 'Operating Expense'),
        ('6200', 'Utilities', 'Expense', 'Operating Expense'),
        ('6300', 'Office Supplies', 'Expense', 'Operating Expense'),
        ('6400', 'Marketing & Advertising', 'Expense', 'Operating Expense'),
        ('6500', 'Software & Subscriptions', 'Expense', 'Operating Expense'),
        ('6900', 'Other Expenses', 'Expense', 'Operating Expense'),
    ]
    
    for code, name, acc_type, subtype in default_accounts:
        account = Account(
            code=code,
            name=name,
            type=acc_type,
            subtype=subtype,
            user_id=user_id
        )
        db.session.add(account)
    
    db.session.commit()


def get_account_balance(account_id):
    """Calculate the current balance of an account"""
    transactions = Transaction.query.filter_by(account_id=account_id).all()
    balance = sum(t.debit - t.credit for t in transactions)
    return balance


def create_journal_entry_from_invoice(invoice):
    """Create journal entry when invoice is marked as sent"""
    # Debit: Accounts Receivable
    # Credit: Revenue
    ar_account = Account.query.filter_by(
        user_id=invoice.user_id, 
        code='1200'
    ).first()
    
    revenue_account = Account.query.filter_by(
        user_id=invoice.user_id, 
        code='4000'
    ).first()
    
    if not ar_account or not revenue_account:
        return
    
    journal_entry = JournalEntry(
        date=invoice.date,
        reference=f"INV-{invoice.invoice_number}",
        description=f"Invoice to {invoice.client.name}",
        user_id=invoice.user_id
    )
    db.session.add(journal_entry)
    db.session.flush()
    
    # Debit AR
    debit_transaction = Transaction(
        journal_entry_id=journal_entry.id,
        account_id=ar_account.id,
        debit=invoice.total,
        credit=0
    )
    
    # Credit Revenue
    credit_transaction = Transaction(
        journal_entry_id=journal_entry.id,
        account_id=revenue_account.id,
        debit=0,
        credit=invoice.total
    )
    
    db.session.add(debit_transaction)
    db.session.add(credit_transaction)
    db.session.commit()


def create_journal_entry_from_payment(payment):
    """Create journal entry when payment is received"""
    # Debit: Cash/Bank
    # Credit: Accounts Receivable
    cash_account = Account.query.filter_by(
        user_id=payment.user_id, 
        code='1010'
    ).first()
    
    ar_account = Account.query.filter_by(
        user_id=payment.user_id, 
        code='1200'
    ).first()
    
    if not cash_account or not ar_account:
        return
    
    journal_entry = JournalEntry(
        date=payment.date,
        reference=f"PAY-{payment.reference}",
        description=f"Payment for Invoice {payment.invoice.invoice_number}",
        user_id=payment.user_id
    )
    db.session.add(journal_entry)
    db.session.flush()
    
    # Debit Cash
    debit_transaction = Transaction(
        journal_entry_id=journal_entry.id,
        account_id=cash_account.id,
        debit=payment.amount,
        credit=0
    )
    
    # Credit AR
    credit_transaction = Transaction(
        journal_entry_id=journal_entry.id,
        account_id=ar_account.id,
        debit=0,
        credit=payment.amount
    )
    
    db.session.add(debit_transaction)
    db.session.add(credit_transaction)
    db.session.commit()


# ==================== ROUTES ====================

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        company_name = request.form.get('company_name')
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists.', 'danger')
            return redirect(url_for('register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already exists.', 'danger')
            return redirect(url_for('register'))
        
        user = User(username=username, email=email, company_name=company_name)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        # Create default chart of accounts
        create_default_accounts(user.id)
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            session['user_id'] = user.id
            session['username'] = user.username
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'danger')
    
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))


@app.route('/dashboard')
@login_required
def dashboard():
    user_id = session['user_id']
    
    # Get financial summary
    total_revenue = db.session.query(db.func.sum(Transaction.credit)).join(Account).filter(
        Account.user_id == user_id,
        Account.type == 'Revenue'
    ).scalar() or 0
    
    total_expenses = db.session.query(db.func.sum(Transaction.debit)).join(Account).filter(
        Account.user_id == user_id,
        Account.type == 'Expense'
    ).scalar() or 0
    
    # Accounts Receivable balance
    ar_account = Account.query.filter_by(user_id=user_id, code='1200').first()
    accounts_receivable = get_account_balance(ar_account.id) if ar_account else 0
    
    # Cash balance
    cash_account = Account.query.filter_by(user_id=user_id, code='1010').first()
    cash_balance = get_account_balance(cash_account.id) if cash_account else 0
    
    # Recent invoices
    recent_invoices = Invoice.query.filter_by(user_id=user_id).order_by(Invoice.created_at.desc()).limit(5).all()
    
    # Invoice statistics
    total_invoices = Invoice.query.filter_by(user_id=user_id).count()
    paid_invoices = Invoice.query.filter_by(user_id=user_id, status='paid').count()
    pending_invoices = Invoice.query.filter_by(user_id=user_id, status='sent').count()
    
    return render_template('dashboard.html',
                         total_revenue=total_revenue,
                         total_expenses=total_expenses,
                         net_income=total_revenue - total_expenses,
                         accounts_receivable=accounts_receivable,
                         cash_balance=cash_balance,
                         recent_invoices=recent_invoices,
                         total_invoices=total_invoices,
                         paid_invoices=paid_invoices,
                         pending_invoices=pending_invoices)


@app.route('/clients')
@login_required
def clients():
    user_id = session['user_id']
    clients = Client.query.filter_by(user_id=user_id).all()
    return render_template('clients.html', clients=clients)


@app.route('/clients/add', methods=['GET', 'POST'])
@login_required
def add_client():
    if request.method == 'POST':
        client = Client(
            name=request.form.get('name'),
            email=request.form.get('email'),
            phone=request.form.get('phone'),
            address=request.form.get('address'),
            tax_id=request.form.get('tax_id'),
            notes=request.form.get('notes'),
            user_id=session['user_id']
        )
        db.session.add(client)
        db.session.commit()
        flash('Client added successfully!', 'success')
        return redirect(url_for('clients'))
    
    return render_template('client_form.html')


@app.route('/clients/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_client(id):
    client = Client.query.get_or_404(id)
    
    if client.user_id != session['user_id']:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('clients'))
    
    if request.method == 'POST':
        client.name = request.form.get('name')
        client.email = request.form.get('email')
        client.phone = request.form.get('phone')
        client.address = request.form.get('address')
        client.tax_id = request.form.get('tax_id')
        client.notes = request.form.get('notes')
        db.session.commit()
        flash('Client updated successfully!', 'success')
        return redirect(url_for('clients'))
    
    return render_template('client_form.html', client=client)


@app.route('/invoices')
@login_required
def invoices():
    user_id = session['user_id']
    invoices = Invoice.query.filter_by(user_id=user_id).order_by(Invoice.date.desc()).all()
    return render_template('invoices.html', invoices=invoices)


@app.route('/invoices/add', methods=['GET', 'POST'])
@login_required
def add_invoice():
    user_id = session['user_id']
    clients = Client.query.filter_by(user_id=user_id).all()
    
    if request.method == 'POST':
        # Generate invoice number
        last_invoice = Invoice.query.filter_by(user_id=user_id).order_by(Invoice.id.desc()).first()
        invoice_number = f"INV-{(last_invoice.id + 1) if last_invoice else 1:05d}"
        
        invoice = Invoice(
            invoice_number=invoice_number,
            client_id=request.form.get('client_id'),
            user_id=user_id,
            date=datetime.strptime(request.form.get('date'), '%Y-%m-%d').date(),
            due_date=datetime.strptime(request.form.get('due_date'), '%Y-%m-%d').date(),
            notes=request.form.get('notes'),
            terms=request.form.get('terms'),
            tax_rate=Decimal(request.form.get('tax_rate', 0))
        )
        db.session.add(invoice)
        db.session.flush()
        
        # Add invoice items
        items = request.form.getlist('item_description[]')
        quantities = request.form.getlist('item_quantity[]')
        prices = request.form.getlist('item_price[]')
        
        subtotal = Decimal('0')
        for desc, qty, price in zip(items, quantities, prices):
            if desc and qty and price:
                quantity = Decimal(qty)
                unit_price = Decimal(price)
                amount = quantity * unit_price
                
                item = InvoiceItem(
                    invoice_id=invoice.id,
                    description=desc,
                    quantity=quantity,
                    unit_price=unit_price,
                    amount=amount
                )
                db.session.add(item)
                subtotal += amount
        
        invoice.subtotal = subtotal
        invoice.tax_amount = subtotal * (invoice.tax_rate / 100)
        invoice.total = subtotal + invoice.tax_amount
        
        db.session.commit()
        flash('Invoice created successfully!', 'success')
        return redirect(url_for('view_invoice', id=invoice.id))
    
    return render_template('invoice_form.html', clients=clients)


@app.route('/invoices/<int:id>')
@login_required
def view_invoice(id):
    invoice = Invoice.query.get_or_404(id)
    
    if invoice.user_id != session['user_id']:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('invoices'))
    
    total_paid = sum(p.amount for p in invoice.payments)
    balance = invoice.total - total_paid
    
    return render_template('invoice_view.html', invoice=invoice, total_paid=total_paid, balance=balance)


@app.route('/invoices/<int:id>/send', methods=['POST'])
@login_required
def send_invoice(id):
    invoice = Invoice.query.get_or_404(id)
    
    if invoice.user_id != session['user_id']:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('invoices'))
    
    invoice.status = 'sent'
    db.session.commit()
    
    # Create journal entry
    create_journal_entry_from_invoice(invoice)
    
    flash('Invoice marked as sent and recorded in ledger!', 'success')
    return redirect(url_for('view_invoice', id=id))


@app.route('/invoices/<int:id>/payments/add', methods=['POST'])
@login_required
def add_payment(id):
    invoice = Invoice.query.get_or_404(id)
    
    if invoice.user_id != session['user_id']:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('invoices'))
    
    payment = Payment(
        invoice_id=id,
        date=datetime.strptime(request.form.get('date'), '%Y-%m-%d').date(),
        amount=Decimal(request.form.get('amount')),
        method=request.form.get('method'),
        reference=request.form.get('reference'),
        notes=request.form.get('notes'),
        user_id=session['user_id']
    )
    db.session.add(payment)
    
    # Update invoice status
    total_paid = sum(p.amount for p in invoice.payments) + payment.amount
    if total_paid >= invoice.total:
        invoice.status = 'paid'
    
    db.session.commit()
    
    # Create journal entry
    create_journal_entry_from_payment(payment)
    
    flash('Payment recorded successfully!', 'success')
    return redirect(url_for('view_invoice', id=id))


@app.route('/accounts')
@login_required
def accounts():
    user_id = session['user_id']
    accounts = Account.query.filter_by(user_id=user_id, is_active=True).order_by(Account.code).all()
    
    # Calculate balances
    account_data = []
    for account in accounts:
        balance = get_account_balance(account.id)
        account_data.append({
            'account': account,
            'balance': balance
        })
    
    return render_template('accounts.html', account_data=account_data)


@app.route('/journal')
@login_required
def journal():
    user_id = session['user_id']
    entries = JournalEntry.query.filter_by(user_id=user_id).order_by(JournalEntry.date.desc()).all()
    return render_template('journal.html', entries=entries)


@app.route('/reports/profit-loss')
@login_required
def profit_loss():
    user_id = session['user_id']
    
    # Get all revenue accounts
    revenue_accounts = Account.query.filter_by(user_id=user_id, type='Revenue').all()
    revenue_data = []
    total_revenue = Decimal('0')
    
    for account in revenue_accounts:
        balance = abs(get_account_balance(account.id))
        revenue_data.append({'account': account, 'amount': balance})
        total_revenue += balance
    
    # Get all expense accounts
    expense_accounts = Account.query.filter_by(user_id=user_id, type='Expense').all()
    expense_data = []
    total_expenses = Decimal('0')
    
    for account in expense_accounts:
        balance = abs(get_account_balance(account.id))
        expense_data.append({'account': account, 'amount': balance})
        total_expenses += balance
    
    net_income = total_revenue - total_expenses
    
    return render_template('profit_loss.html',
                         revenue_data=revenue_data,
                         expense_data=expense_data,
                         total_revenue=total_revenue,
                         total_expenses=total_expenses,
                         net_income=net_income)


@app.route('/reports/balance-sheet')
@login_required
def balance_sheet():
    user_id = session['user_id']
    
    # Assets
    asset_accounts = Account.query.filter_by(user_id=user_id, type='Asset').all()
    assets_data = []
    total_assets = Decimal('0')
    
    for account in asset_accounts:
        balance = get_account_balance(account.id)
        assets_data.append({'account': account, 'amount': balance})
        total_assets += balance
    
    # Liabilities
    liability_accounts = Account.query.filter_by(user_id=user_id, type='Liability').all()
    liabilities_data = []
    total_liabilities = Decimal('0')
    
    for account in liability_accounts:
        balance = abs(get_account_balance(account.id))
        liabilities_data.append({'account': account, 'amount': balance})
        total_liabilities += balance
    
    # Equity
    equity_accounts = Account.query.filter_by(user_id=user_id, type='Equity').all()
    equity_data = []
    total_equity = Decimal('0')
    
    for account in equity_accounts:
        balance = abs(get_account_balance(account.id))
        equity_data.append({'account': account, 'amount': balance})
        total_equity += balance
    
    return render_template('balance_sheet.html',
                         assets_data=assets_data,
                         liabilities_data=liabilities_data,
                         equity_data=equity_data,
                         total_assets=total_assets,
                         total_liabilities=total_liabilities,
                         total_equity=total_equity)


# ==================== INITIALIZATION ====================

def init_db():
    with app.app_context():
        db.create_all()
        print("Database initialized!")


if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)
