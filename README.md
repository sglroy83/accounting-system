# AccounTrack - Accounting & Invoicing System

A complete accounting and invoicing system designed for advertising companies, with support for double-entry bookkeeping, invoice management, and financial reporting.

## Features

✅ **Invoice Management**
- Create, send, and track invoices
- Multiple invoice items with automatic calculations
- Tax calculation support
- PDF-ready invoice printing
- Payment tracking

✅ **Client Management**
- Store client information
- Track client invoices and payments
- Comprehensive client profiles

✅ **Accounting System**
- Double-entry bookkeeping
- Automatic journal entries from invoices and payments
- Chart of accounts
- Account balances in real-time

✅ **Financial Reports**
- Dashboard with financial overview
- Profit & Loss Statement
- Balance Sheet
- Journal entry history

✅ **Multi-User Support**
- User authentication and registration
- Each user has their own company data
- Ready for SaaS/white-label deployment

## Technology Stack

- **Backend:** Python + Flask
- **Database:** SQLite (development) / PostgreSQL (production)
- **Frontend:** Bootstrap 5 + vanilla JavaScript
- **Deployment:** Railway.app or Render.com ready

## Installation & Setup

### Local Development

1. **Install Python** (3.9 or higher)
   - Download from: https://www.python.org/downloads/
   - During installation, check "Add Python to PATH"

2. **Download the project files**
   - Save all files to a folder (e.g., `C:\accounting-system` or `~/accounting-system`)

3. **Open Terminal/Command Prompt**
   - Windows: Press Win+R, type `cmd`, press Enter
   - Mac: Press Cmd+Space, type `terminal`, press Enter
   - Navigate to your project folder:
     ```bash
     cd C:\accounting-system
     # or on Mac/Linux:
     cd ~/accounting-system
     ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Run the application**
   ```bash
   python app.py
   ```

6. **Open your browser**
   - Go to: http://localhost:5000
   - Register a new account
   - Start using the system!

## Deployment to Production (Railway.app - FREE)

Railway.app offers the easiest deployment with a free tier:

### Step-by-Step Railway Deployment:

1. **Create a Railway account**
   - Go to: https://railway.app
   - Sign up with GitHub (recommended)

2. **Install Railway CLI** (optional but helpful)
   ```bash
   npm install -g @railway/cli
   ```
   Or use the web interface (easier for beginners)

3. **Prepare your project**
   - Make sure all files are in one folder
   - You already have `requirements.txt`

4. **Create a new project on Railway**
   - Click "New Project"
   - Select "Deploy from GitHub repo" (if you uploaded to GitHub)
   - OR select "Empty Project" and we'll deploy manually

5. **Add PostgreSQL database**
   - In your Railway project, click "+ New"
   - Select "Database" → "PostgreSQL"
   - Railway will automatically create and configure it

6. **Deploy your application**
   
   **Option A: Via GitHub (Recommended)**
   - Push your code to GitHub
   - Connect Railway to your GitHub repository
   - Railway will auto-deploy
   
   **Option B: Via Railway CLI**
   ```bash
   railway login
   railway init
   railway up
   ```

7. **Set environment variables**
   - In Railway project settings, add:
     - `SECRET_KEY`: Generate a random string (e.g., `python -c "import os; print(os.urandom(24).hex())"`)
   - Railway automatically sets DATABASE_URL

8. **Generate domain**
   - Click "Settings" → "Generate Domain"
   - You'll get a free URL like: `https://your-app.railway.app`

9. **Initialize database**
   - Your app will automatically create tables on first run
   - Visit your domain and register an account

## Alternative Deployment: Render.com (Also FREE)

1. **Create Render account**
   - Go to: https://render.com
   - Sign up (free tier available)

2. **Create new Web Service**
   - Click "New +" → "Web Service"
   - Connect your GitHub repo OR upload files

3. **Configure service**
   - **Name:** accountrack (or your choice)
   - **Environment:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`

4. **Add PostgreSQL database**
   - In Render dashboard, create new PostgreSQL database
   - Copy the "Internal Database URL"

5. **Set environment variables**
   - In Web Service settings → Environment:
     - `DATABASE_URL`: (paste PostgreSQL URL)
     - `SECRET_KEY`: (generate random string)
     - `PYTHON_VERSION`: 3.11.0

6. **Deploy**
   - Click "Create Web Service"
   - Wait for deployment (5-10 minutes)
   - Your app will be live!

## Configuration

### Environment Variables

- `SECRET_KEY`: Secret key for session management (required in production)
- `DATABASE_URL`: Database connection string (auto-configured on Railway/Render)

### Default Accounts

When you register, the system automatically creates these accounts:

**Assets:**
- 1000 - Cash
- 1010 - Bank Account
- 1200 - Accounts Receivable
- 1500 - Equipment

**Liabilities:**
- 2000 - Accounts Payable
- 2100 - Credit Card
- 2500 - Long-term Debt

**Equity:**
- 3000 - Owner's Equity
- 3100 - Retained Earnings

**Revenue:**
- 4000 - Advertising Revenue
- 4100 - Consulting Revenue
- 4900 - Other Revenue

**Expenses:**
- 5000 - Media Buying Costs
- 6000 - Salaries & Wages
- 6100 - Rent
- 6200 - Utilities
- 6300 - Office Supplies
- 6400 - Marketing & Advertising
- 6500 - Software & Subscriptions
- 6900 - Other Expenses

## Usage Guide

### Creating Your First Invoice

1. **Add a Client**
   - Go to "Clients" in the sidebar
   - Click "Add Client"
   - Fill in client information
   - Save

2. **Create Invoice**
   - Go to "Invoices" → "Create Invoice"
   - Select client
   - Add invoice items (description, quantity, price)
   - Set tax rate if applicable
   - Save invoice

3. **Send Invoice**
   - View the invoice
   - Click "Mark as Sent"
   - This creates accounting entries automatically

4. **Record Payment**
   - When payment received, go to invoice
   - Use "Record Payment" form
   - Enter amount, date, and payment method
   - System updates accounting automatically

### Understanding the Reports

**Dashboard:**
- Quick overview of financial health
- Total revenue, expenses, net income
- Accounts receivable and cash balances
- Recent invoices

**Profit & Loss:**
- Shows all revenue and expenses
- Calculate net income/loss
- View profit margin

**Balance Sheet:**
- Assets = Liabilities + Equity
- Financial position snapshot
- Shows account balances

**Journal Entries:**
- All accounting transactions
- Double-entry bookkeeping records
- Audit trail

## For SaaS/White-Label Deployment

To convert this to a multi-tenant SaaS:

1. **Custom Domains:**
   - Use Railway/Render custom domain features
   - Add domain verification

2. **Branding:**
   - Edit `templates/base.html` to change logo and colors
   - Customize email templates (add these yourself)

3. **Subscription Management:**
   - Integrate Stripe for payments
   - Add subscription tiers
   - Implement usage limits

4. **Multi-Tenancy:**
   - Already built-in! Each user has isolated data
   - Add company/tenant model for team features

## Security Notes

⚠️ **Important for Production:**

1. **Change SECRET_KEY:**
   ```bash
   python -c "import os; print(os.urandom(24).hex())"
   ```
   Use the output as your SECRET_KEY environment variable

2. **Use HTTPS:**
   - Railway and Render provide free SSL
   - Never use HTTP in production

3. **Database Backups:**
   - Railway: Automatic backups included
   - Render: Enable backup feature
   - Consider additional backup strategy

4. **Regular Updates:**
   - Keep dependencies updated
   - Monitor security advisories

## Troubleshooting

**Can't access after deployment?**
- Check if service is running in Railway/Render dashboard
- Verify environment variables are set
- Check application logs

**Database errors?**
- Ensure DATABASE_URL is correctly set
- Check database is running
- Review connection settings

**Login not working?**
- Clear browser cookies
- Check SECRET_KEY is set
- Verify database tables created

## Support & Customization

This system is ready to use and fully customizable. Common customizations:

- Add more invoice fields
- Create custom reports
- Add expense tracking features
- Integrate with payment gateways
- Add email notifications
- Create mobile app interface

## License

This project is created for your use. Feel free to modify and deploy for your business!

## Next Steps

1. Deploy to Railway or Render
2. Register your account
3. Add your clients
4. Start creating invoices!

For questions or issues, refer to Flask and SQLAlchemy documentation.
