# QUICK START GUIDE - AccounTrack

## I've Never Coded Before - Where Do I Start?

Don't worry! This guide will walk you through everything step by step.

---

## OPTION 1: Deploy Online (FREE & EASIEST) ⭐ RECOMMENDED

This gets your accounting system online in 15 minutes, no coding needed!

### Using Railway.app (Simplest Method):

1. **Sign up for Railway**
   - Go to: https://railway.app
   - Click "Login" → "Login with GitHub"
   - Create a GitHub account if you don't have one (it's free)

2. **Upload your code to GitHub**
   - Go to: https://github.com
   - Click the "+" icon (top right) → "New repository"
   - Name it: `accounting-system`
   - Check "Add a README file"
   - Click "Create repository"
   - Click "uploading an existing file"
   - Drag and drop ALL the files from this project
   - Click "Commit changes"

3. **Deploy on Railway**
   - Go back to Railway.app
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Choose your `accounting-system` repository
   - Click "Deploy Now"

4. **Add Database**
   - In your Railway project, click "+ New"
   - Select "Database" → "PostgreSQL"
   - Wait for it to provision (30 seconds)

5. **Set Secret Key**
   - Click on your web service (not database)
   - Go to "Variables" tab
   - Click "+ New Variable"
   - Name: `SECRET_KEY`
   - Value: Type any random text (at least 20 characters)
   - Example: `my-super-secret-key-12345-abcde`

6. **Get Your Website URL**
   - Click "Settings" tab
   - Click "Generate Domain"
   - You'll get a URL like: `https://accounting-system-production-xxxx.up.railway.app`
   - Click on it!

7. **Create Your Account**
   - On the website, click "Register here"
   - Fill in your company details
   - You're done! Start using your accounting system!

**Your site is now LIVE on the internet!** 🎉

---

## OPTION 2: Run Locally (On Your Computer)

If you want to test it on your computer first:

### Windows:

1. **Install Python**
   - Go to: https://www.python.org/downloads/
   - Download Python 3.11
   - Run installer
   - ⚠️ CHECK the box "Add Python to PATH"
   - Click "Install Now"

2. **Download Project Files**
   - Download all files to a folder like `C:\accounting`

3. **Open Command Prompt**
   - Press `Windows Key + R`
   - Type: `cmd`
   - Press Enter

4. **Navigate to Project**
   ```
   cd C:\accounting
   ```

5. **Install Requirements**
   ```
   pip install -r requirements.txt
   ```

6. **Run the Application**
   ```
   python app.py
   ```

7. **Open Your Browser**
   - Go to: http://localhost:5000
   - Register and start using!

### Mac:

1. **Open Terminal**
   - Press `Cmd + Space`
   - Type: `terminal`
   - Press Enter

2. **Check if Python is installed**
   ```bash
   python3 --version
   ```
   If not installed, download from: https://www.python.org/downloads/

3. **Navigate to Project Folder**
   ```bash
   cd ~/Downloads/accounting-system
   # (adjust path to where you saved files)
   ```

4. **Install Requirements**
   ```bash
   pip3 install -r requirements.txt
   ```

5. **Run Application**
   ```bash
   python3 app.py
   ```

6. **Open Browser**
   - Go to: http://localhost:5000

---

## What to Do After Setup

### 1. Register Your Account
- Company Name: Your business name
- Username: Your login name
- Email: Your email
- Password: At least 6 characters

### 2. Add Your First Client
- Click "Clients" in sidebar
- Click "Add Client"
- Fill in client details
- Click "Save Client"

### 3. Create Your First Invoice
- Click "Invoices" → "Create Invoice"
- Select your client
- Add items:
  - Description: What you're billing for (e.g., "Facebook Ads Management - January")
  - Quantity: Usually 1
  - Price: Your rate (e.g., 2500.00)
- Set tax rate if needed (e.g., 10 for 10%)
- Click "Create Invoice"

### 4. Send the Invoice
- View the invoice you just created
- Click "Mark as Sent"
- This records it in your accounting system
- You can print it (Print button) and email/send to client

### 5. Record Payment
- When client pays, go to the invoice
- Scroll down to "Record Payment"
- Enter amount, date, payment method
- Click "Record Payment"
- System automatically updates your accounts!

### 6. View Your Financial Reports
- **Dashboard**: See overview of your finances
- **Profit & Loss**: See how much money you're making
- **Balance Sheet**: See your financial position
- **Journal Entries**: See all accounting transactions

---

## Common Questions

**Q: Is this really free?**
A: Yes! Railway.app offers $5 free credit per month, which is enough for small businesses. When you grow, plans start at $5/month.

**Q: Can my accountant access this?**
A: You can give them your login credentials, or export reports as PDFs (use Print button).

**Q: Can I use my own domain (like accounting.mycompany.com)?**
A: Yes! In Railway, go to Settings → Custom Domain and follow instructions.

**Q: How do I backup my data?**
A: Railway automatically backs up your database. You can also export data from the reports.

**Q: Can I customize the look/branding?**
A: Yes! You'll need to edit the HTML files in the `templates` folder. The main file is `base.html`.

**Q: What if I want to add features?**
A: You can modify the Python code in `app.py` or hire a developer to customize it.

**Q: Is my data secure?**
A: Yes! Railway uses SSL (https) and the data is encrypted. Make sure to use a strong password.

**Q: Can multiple people use this?**
A: Yes! Each user creates their own account and has separate data. Perfect for accounting firms serving multiple clients.

---

## Need Help?

### If deployment fails:
1. Check Railway logs (in the deployment tab)
2. Make sure all files were uploaded
3. Verify SECRET_KEY is set
4. Ensure PostgreSQL database is connected

### If login doesn't work:
1. Make sure you registered first
2. Clear browser cookies
3. Try a different browser

### If calculations are wrong:
1. Check invoice items are correct
2. Verify tax rate is entered as a number (e.g., 10 not 10%)
3. Make sure quantities and prices are numbers

---

## Congratulations! 🎉

You now have a professional accounting system running! 

**What makes this special:**
- ✅ Double-entry bookkeeping (like real accounting software)
- ✅ Professional invoices
- ✅ Automatic financial reports
- ✅ Payment tracking
- ✅ Client management
- ✅ Real-time account balances

**Your next steps:**
1. Start adding your real clients
2. Create actual invoices
3. Record real payments
4. Monitor your financial reports
5. Show it to your accountant!

**Want to go PRO?**
- Add email sending for invoices
- Integrate Stripe for online payments
- Add more custom reports
- Create mobile app version
- Add team members and permissions

This system can grow with your business. Start simple, add features as you need them!
