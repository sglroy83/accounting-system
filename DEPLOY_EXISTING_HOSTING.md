# Deploying to Your Existing Hosting

## Step 1: Identify Your Hosting Type

Your hosting service is likely one of these types:

### A. **Shared Hosting** (cPanel, Plesk, etc.)
Examples: Bluehost, HostGator, GoDaddy, SiteGround, Namecheap
- Usually has cPanel interface
- Primarily for PHP/WordPress
- **CAN work but requires Python support**

### B. **VPS/Cloud Server** (Full server access)
Examples: DigitalOcean, Linode, Vultr, AWS EC2, Google Cloud
- You have SSH/root access
- **BEST option - full control**

### C. **Managed Hosting** (Platform-specific)
Examples: Heroku, Platform.sh, Google App Engine
- Designed for app deployment
- **EASY option**

### D. **WordPress/PHP-Only Hosting**
- Only supports WordPress/PHP
- **Won't work - need Python support**

---

## Check Your Hosting Capabilities

### Quick Test - Can You Run Python?

**If you have cPanel:**
1. Log into cPanel
2. Look for "Setup Python App" or "Python Selector"
3. If you see it → You can deploy! (see Section I below)
4. If not → You'll need to use subdomain workaround (see Section II)

**If you have SSH access:**
```bash
ssh yourusername@yourserver.com
python3 --version
```
If you get a version number → Perfect! (see Section III below)

---

## SECTION I: Deploying on cPanel with Python Support

Many modern cPanel hosts support Python apps!

### Step-by-Step for cPanel:

1. **Upload Files**
   - Log into cPanel
   - Go to File Manager
   - Create folder: `public_html/accounting` (or your preferred path)
   - Upload all your project files there

2. **Set Up Python App**
   - In cPanel, find "Setup Python App" or "Python"
   - Click "Create Application"
   - **Python version:** 3.9 or higher
   - **Application root:** `/home/yourusername/public_html/accounting`
   - **Application URL:** Choose subdomain or path (e.g., `accounting.yourdomain.com`)
   - **Application startup file:** `app.py`
   - **Application Entry point:** `app`
   - Click "Create"

3. **Install Dependencies**
   - cPanel will show a command to activate virtual environment
   - Click "Enter to the virtual environment"
   - Run:
     ```bash
     pip install -r requirements.txt
     ```

4. **Configure Environment**
   - In the Python App settings, add environment variables:
     - `SECRET_KEY` = (generate random string)
     - `DATABASE_URL` = `sqlite:///accounting.db` (for SQLite)
   
5. **Set Up Database** (Two Options)

   **Option A - SQLite (Easier):**
   - Already configured by default
   - Files stored on your server
   
   **Option B - MySQL (More Robust):**
   - Create MySQL database in cPanel
   - Modify `app.py` line 18:
     ```python
     app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 
         'mysql://username:password@localhost/database_name')
     ```
   - Add to `requirements.txt`:
     ```
     pymysql==1.1.0
     ```
   - Install: `pip install pymysql`

6. **Start Application**
   - Click "Restart" in Python App interface
   - Visit your URL!

---

## SECTION II: Subdomain Method (Point Subdomain to Railway/Render)

If your hosting doesn't support Python, use this clever workaround:

### Setup:

1. **Deploy on Railway** (as per QUICKSTART.md)
   - Follow the Railway deployment steps
   - Your app will be at: `https://yourapp.railway.app`

2. **Point Subdomain to Railway**
   - In your domain registrar (GoDaddy, Namecheap, etc.):
     - Create CNAME record:
       - **Name:** `accounting` (or `app`, `billing`, whatever you want)
       - **Value:** Your Railway URL (without https://)
   
3. **Configure Custom Domain in Railway**
   - In Railway project settings
   - Click "Add Custom Domain"
   - Enter: `accounting.yourdomain.com`
   - Railway will provide verification instructions
   
4. **Done!**
   - Your app runs on Railway (free/cheap)
   - Accessible at: `https://accounting.yourdomain.com`
   - Uses your existing domain!

**Pros:**
- Works with ANY domain/hosting
- Free or very cheap ($5/month)
- SSL certificate included
- Easy updates

**Cons:**
- App not technically on your hosting
- Requires Railway account

---

## SECTION III: VPS/Cloud Server Deployment (Full Control)

If you have SSH access and root/sudo privileges:

### Prerequisites:
- Ubuntu 20.04+ (or similar Linux)
- SSH access
- Domain pointed to server IP

### Deployment Steps:

1. **Connect to Server**
   ```bash
   ssh root@your-server-ip
   ```

2. **Install Python & Dependencies**
   ```bash
   sudo apt update
   sudo apt install python3 python3-pip python3-venv nginx -y
   ```

3. **Create Application User** (optional but recommended)
   ```bash
   sudo adduser accountrack
   sudo su - accountrack
   ```

4. **Upload Files**
   ```bash
   mkdir ~/accounting-app
   cd ~/accounting-app
   ```
   
   Upload files via SCP from your local machine:
   ```bash
   scp -r /path/to/your/files/* accountrack@your-server-ip:~/accounting-app/
   ```

5. **Set Up Virtual Environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   pip install gunicorn
   ```

6. **Configure Environment Variables**
   ```bash
   export SECRET_KEY="your-super-secret-random-key-here"
   export DATABASE_URL="sqlite:////home/accountrack/accounting-app/accounting.db"
   ```
   
   Make permanent in `~/.bashrc`:
   ```bash
   echo 'export SECRET_KEY="your-secret-key"' >> ~/.bashrc
   echo 'export DATABASE_URL="sqlite:////home/accountrack/accounting-app/accounting.db"' >> ~/.bashrc
   ```

7. **Test Application**
   ```bash
   python app.py
   ```
   Visit: http://your-server-ip:5000

8. **Set Up Gunicorn Service**
   
   Exit to root user:
   ```bash
   exit
   ```
   
   Create service file:
   ```bash
   sudo nano /etc/systemd/system/accountrack.service
   ```
   
   Add:
   ```ini
   [Unit]
   Description=AccounTrack Accounting System
   After=network.target

   [Service]
   User=accountrack
   WorkingDirectory=/home/accountrack/accounting-app
   Environment="PATH=/home/accountrack/accounting-app/venv/bin"
   Environment="SECRET_KEY=your-secret-key-here"
   Environment="DATABASE_URL=sqlite:////home/accountrack/accounting-app/accounting.db"
   ExecStart=/home/accountrack/accounting-app/venv/bin/gunicorn --workers 3 --bind 0.0.0.0:5000 app:app

   [Install]
   WantedBy=multi-user.target
   ```

   Enable and start:
   ```bash
   sudo systemctl enable accountrack
   sudo systemctl start accountrack
   sudo systemctl status accountrack
   ```

9. **Configure Nginx**
   ```bash
   sudo nano /etc/nginx/sites-available/accountrack
   ```
   
   Add:
   ```nginx
   server {
       listen 80;
       server_name accounting.yourdomain.com;  # Change this!

       location / {
           proxy_pass http://127.0.0.1:5000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
       }
   }
   ```

   Enable site:
   ```bash
   sudo ln -s /etc/nginx/sites-available/accountrack /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl restart nginx
   ```

10. **Set Up SSL (Free HTTPS)**
    ```bash
    sudo apt install certbot python3-certbot-nginx -y
    sudo certbot --nginx -d accounting.yourdomain.com
    ```

11. **Point Domain**
    - In your domain DNS settings:
      - Create A record pointing to your server IP
      - Or update existing domain's A record

12. **Done!**
    - Visit: https://accounting.yourdomain.com
    - Your app is running!

### Managing the App:
```bash
# Restart app
sudo systemctl restart accountrack

# View logs
sudo journalctl -u accountrack -f

# Update app
cd /home/accountrack/accounting-app
git pull  # if using git
sudo systemctl restart accountrack
```

---

## SECTION IV: Alternative - Docker Deployment

If your hosting supports Docker:

1. **Create Dockerfile**
   
   I'll create this for you - save as `Dockerfile`:
   ```dockerfile
   FROM python:3.11-slim

   WORKDIR /app

   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt

   COPY . .

   ENV SECRET_KEY=change-this-in-production
   ENV DATABASE_URL=sqlite:///accounting.db

   EXPOSE 5000

   CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "3", "app:app"]
   ```

2. **Build and Run**
   ```bash
   docker build -t accountrack .
   docker run -d -p 5000:5000 \
     -e SECRET_KEY="your-secret-key" \
     -v /path/to/data:/app \
     --name accountrack \
     accountrack
   ```

---

## Database Options for Your Hosting

### Option 1: SQLite (Default - Easiest)
- Already configured
- Perfect for small businesses
- No additional setup needed

### Option 2: MySQL (If Available on Hosting)
Your hosting likely includes MySQL/MariaDB!

**Setup:**
1. Create database in cPanel/Plesk
2. Update `requirements.txt`, add: `pymysql==1.1.0`
3. Change in `app.py`:
   ```python
   app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://username:password@localhost/database_name'
   ```

### Option 3: PostgreSQL (Most Robust)
If your hosting offers PostgreSQL:

**Already configured!** Just set DATABASE_URL:
```bash
export DATABASE_URL="postgresql://username:password@localhost/database_name"
```

---

## Troubleshooting Common Hosting Issues

### "Python Not Found"
- Your hosting might not support Python
- Solution: Use subdomain method (Section II)

### "Permission Denied"
```bash
chmod +x app.py
chmod -R 755 /path/to/app
```

### "Port Already in Use"
- Change port in app.py or use port 8080, 8000, etc.

### "Can't Connect to Database"
- Check file permissions (SQLite)
- Verify credentials (MySQL/PostgreSQL)

### "502 Bad Gateway" (Nginx)
- Check if app is running: `sudo systemctl status accountrack`
- Check logs: `sudo journalctl -u accountrack -f`

---

## Which Method Should You Choose?

**✅ Use cPanel Python Setup** if:
- Your host supports Python apps
- You want everything in one place
- You have cPanel access

**✅ Use Subdomain Method** if:
- Host doesn't support Python
- You want easiest setup
- You're okay with app hosted elsewhere

**✅ Use VPS Method** if:
- You have SSH/root access
- You want full control
- You're comfortable with command line

**✅ Use Docker** if:
- Your hosting supports Docker
- You want easy updates
- You need isolation

---

## Next Steps

1. **Identify your hosting type** (check your control panel)
2. **Choose appropriate method** from above
3. **Follow that section's steps**
4. **Test your deployment**
5. **Update DNS if needed**

Need help? Let me know:
- What hosting provider you use
- What control panel you have (cPanel, Plesk, custom?)
- If you have SSH access

I can give you specific instructions for your exact setup!
