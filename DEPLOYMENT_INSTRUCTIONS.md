# 🚀 Rank Tracker - Deployment Instructions

## Overview

This guide provides step-by-step instructions for deploying your Rank Tracker application to various cloud platforms. The application is a full-stack Flask application with SQLite database, ready for production deployment.

---

## 📦 What's Included

### Core Application Files:
- `app_deploy.py` - Unified Flask application (backend + frontend)
- `templates/index.html` - Main dashboard interface
- `static/styles.css` - Professional styling
- `static/app.js` - Frontend JavaScript logic
- `rank_tracker.db` - SQLite database

### Deployment Configuration Files:
- `requirements_deploy.txt` - Python dependencies
- `Procfile` - Heroku configuration
- `render.yaml` - Render.com configuration
- `railway.json` - Railway.app configuration
- `vercel.json` - Vercel configuration
- `runtime.txt` - Python version specification
- `.gitignore` - Git ignore rules

---

## 🎯 Quick Start - Choose Your Platform

### Option 1: Render.com (Recommended - FREE Tier Available)

**Why Render?**
- ✅ Free tier available
- ✅ Automatic deploys from GitHub
- ✅ Built-in SSL certificates
- ✅ Easy database persistence
- ✅ No credit card required for free tier

**Steps:**

1. **Create a GitHub Repository**
   ```bash
   cd /path/to/rank_tracker
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/rank-tracker.git
   git push -u origin main
   ```

2. **Deploy to Render**
   - Go to [https://render.com](https://render.com)
   - Sign up / Log in
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Render will auto-detect the `render.yaml` configuration
   - Click "Create Web Service"
   - Wait 3-5 minutes for deployment

3. **Access Your App**
   - Your app will be live at: `https://rank-tracker.onrender.com`
   - The database will persist automatically

**Configuration:**
- Build Command: `pip install -r requirements_deploy.txt`
- Start Command: `gunicorn app_deploy:app`
- Environment Variables: None required (DataForSEO credentials are in the code)

---

### Option 2: Railway.app (Easy + Fast)

**Why Railway?**
- ✅ $5 free credits per month
- ✅ Extremely fast deployments
- ✅ Great developer experience
- ✅ Automatic HTTPS

**Steps:**

1. **Push to GitHub** (same as above)

2. **Deploy to Railway**
   - Go to [https://railway.app](https://railway.app)
   - Sign up with GitHub
   - Click "New Project" → "Deploy from GitHub repo"
   - Select your repository
   - Railway will auto-detect the `railway.json` configuration
   - Click "Deploy Now"

3. **Generate Domain**
   - Go to Settings → Generate Domain
   - Your app will be at: `https://your-app.up.railway.app`

**Configuration:**
- Start Command: `gunicorn app_deploy:app`
- Auto-detected from `railway.json`

---

### Option 3: Heroku (Classic Platform)

**Why Heroku?**
- ✅ Well-established platform
- ✅ Good documentation
- ✅ Easy scaling options

**Steps:**

1. **Install Heroku CLI**
   ```bash
   # macOS
   brew install heroku/brew/heroku
   
   # Windows
   # Download from https://devcenter.heroku.com/articles/heroku-cli
   
   # Linux
   curl https://cli-assets.heroku.com/install.sh | sh
   ```

2. **Deploy to Heroku**
   ```bash
   cd /path/to/rank_tracker
   
   # Login to Heroku
   heroku login
   
   # Create app
   heroku create rank-tracker-app
   
   # Deploy
   git init
   git add .
   git commit -m "Initial commit"
   git push heroku main
   
   # Open app
   heroku open
   ```

3. **View Logs**
   ```bash
   heroku logs --tail
   ```

**Configuration:**
- Automatically detected from `Procfile`
- Python version from `runtime.txt`

---

### Option 4: Vercel (Frontend Focused)

**Why Vercel?**
- ✅ Best for serverless deployments
- ✅ Lightning fast CDN
- ✅ Free tier generous

**Steps:**

1. **Install Vercel CLI**
   ```bash
   npm install -g vercel
   ```

2. **Deploy**
   ```bash
   cd /path/to/rank_tracker
   vercel
   ```

3. **Follow Prompts**
   - Setup and deploy
   - Link to your account
   - Your app will be at: `https://your-app.vercel.app`

**Configuration:**
- Automatically detected from `vercel.json`

---

### Option 5: PythonAnywhere (Python Specialist)

**Why PythonAnywhere?**
- ✅ Python-focused hosting
- ✅ Free tier available
- ✅ Simple configuration

**Steps:**

1. **Sign Up**
   - Go to [https://www.pythonanywhere.com](https://www.pythonanywhere.com)
   - Create free account

2. **Upload Files**
   - Use "Files" tab to upload all files
   - Or clone from GitHub

3. **Configure Web App**
   - Go to "Web" tab → "Add a new web app"
   - Choose "Flask"
   - Set source code path
   - Set WSGI configuration to point to `app_deploy.py`
   - Set virtualenv and install requirements

4. **Reload**
   - Click "Reload" button
   - Access at: `https://yourusername.pythonanywhere.com`

---

## 🔧 Environment Variables (Optional)

If you want to move credentials out of the code:

```bash
# Set these in your platform's environment variables section
DATAFORSEO_USERNAME=info@exactfunnel.com
DATAFORSEO_PASSWORD=664909de6efb8172
PORT=10000
```

Then update `app_deploy.py`:
```python
DATAFORSEO_USERNAME = os.environ.get('DATAFORSEO_USERNAME', 'info@exactfunnel.com')
DATAFORSEO_PASSWORD = os.environ.get('DATAFORSEO_PASSWORD', '664909de6efb8172')
```

---

## 📊 Database Persistence

### SQLite Persistence Tips:

**Render.com:**
- Use a persistent disk volume
- In Render Dashboard: Add Disk → Mount at `/opt/render/project/src`

**Railway.app:**
- Automatically persists files
- Or use Railway's PostgreSQL add-on for production

**Heroku:**
- SQLite files don't persist (dyno restarts)
- Recommend using Heroku Postgres add-on for production

---

## 🧪 Testing Your Deployment

After deployment, test these endpoints:

```bash
# Health check
curl https://your-app-url.com/api/health

# View domains
curl https://your-app-url.com/api/domains

# Add domain
curl -X POST https://your-app-url.com/api/domains \
  -H "Content-Type: application/json" \
  -d '{"domain_name": "example.com"}'
```

---

## 🎨 Customization

### Change Theme Colors:
Edit `static/styles.css`:
```css
/* Change gradient colors */
background: linear-gradient(135deg, #YOUR_COLOR_1 0%, #YOUR_COLOR_2 100%);
```

### Add Custom Features:
- Edit `app_deploy.py` for backend logic
- Edit `static/app.js` for frontend functionality
- Edit `templates/index.html` for structure

---

## 🐛 Troubleshooting

### App Won't Start:
```bash
# Check logs
# Render: View in dashboard
# Railway: View in dashboard
# Heroku: heroku logs --tail
```

### Database Issues:
```bash
# Reinitialize database
# Access your app shell and run:
python
>>> from app_deploy import init_db
>>> init_db()
```

### API Errors:
- Verify DataForSEO credentials in `app_deploy.py`
- Check API quota at DataForSEO dashboard
- Review error logs

---

## 📈 Scaling Tips

### Performance:
- Use PostgreSQL instead of SQLite for production
- Add Redis for caching
- Implement Celery for background tasks

### Monitoring:
- Set up error tracking (Sentry, Rollbar)
- Monitor API usage (DataForSEO dashboard)
- Track application metrics

---

## 🎯 Recommended Platform Comparison

| Platform | Free Tier | Ease | Speed | Best For |
|----------|-----------|------|-------|----------|
| **Render** | ✅ Yes | ⭐⭐⭐⭐⭐ | Fast | Beginners, Production |
| **Railway** | 💵 $5 credits | ⭐⭐⭐⭐⭐ | Very Fast | Developers |
| **Heroku** | ⚠️ Limited | ⭐⭐⭐⭐ | Medium | Classic Apps |
| **Vercel** | ✅ Yes | ⭐⭐⭐ | Very Fast | Serverless |
| **PythonAnywhere** | ✅ Yes | ⭐⭐⭐ | Medium | Python Projects |

---

## 🚀 Next Steps After Deployment

1. **Add Custom Domain** (Optional)
   - Configure DNS settings
   - Add domain in platform dashboard
   - Enable HTTPS

2. **Set Up Monitoring**
   - Configure uptime monitoring
   - Set up error alerts
   - Track usage metrics

3. **Schedule Automated Fetches**
   - Use cron jobs or scheduled tasks
   - Implement webhook endpoints
   - Configure background workers

4. **Enhance Security**
   - Add authentication
   - Implement rate limiting
   - Use environment variables for secrets

---

## 📞 Support

- **DataForSEO API Issues**: [https://dataforseo.com/support](https://dataforseo.com/support)
- **Platform Support**:
  - Render: [https://render.com/docs](https://render.com/docs)
  - Railway: [https://docs.railway.app](https://docs.railway.app)
  - Heroku: [https://devcenter.heroku.com](https://devcenter.heroku.com)

---

## ✅ Success Checklist

- [ ] Application files ready
- [ ] GitHub repository created
- [ ] Platform account created
- [ ] App deployed successfully
- [ ] Health check endpoint working
- [ ] Can add domains via UI
- [ ] Can add keywords via UI
- [ ] Can fetch live rankings
- [ ] Dashboard displays correctly
- [ ] Charts rendering properly

---

**Congratulations! Your Rank Tracker is now live! 🎉**

Access your dashboard and start tracking your SEO rankings today!
