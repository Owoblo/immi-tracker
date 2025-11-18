# Deploying Immigration Tracker to Render.com

This guide walks you through deploying the Immigration Tracker to Render.com's free tier.

## Prerequisites

- GitHub account
- Render.com account (sign up at https://render.com)
- This repository pushed to GitHub

## Deployment Steps

### 1. Push Your Code to GitHub

Make sure all your latest changes are committed and pushed to GitHub:

```bash
git add .
git commit -m "Add Render deployment configuration"
git push origin claude/scan-git-repo-01M69w5KgiGXEC5jBzazK9ui
```

### 2. Connect Render to Your GitHub Repository

1. Go to https://render.com and sign in
2. Click **"New +"** in the top right
3. Select **"Blueprint"**
4. Click **"Connect GitHub"** and authorize Render to access your repositories
5. Find and select your `immi-tracker` repository
6. Select the branch: `claude/scan-git-repo-01M69w5KgiGXEC5jBzazK9ui`

### 3. Deploy from Blueprint

1. Render will detect the `render.yaml` file automatically
2. Review the services that will be created:
   - **immitracker-db**: PostgreSQL database (free tier)
   - **immitracker-backend**: FastAPI backend service
   - **immitracker-frontend**: React frontend service
   - **immitracker-scheduler**: Background worker for data updates

3. Click **"Apply"** to start the deployment

### 4. Wait for Deployment

Render will now:
- Create the PostgreSQL database
- Build and deploy the backend (5-10 minutes)
- Build and deploy the frontend (3-5 minutes)
- Start the scheduler service

You can monitor progress in the Render dashboard.

### 5. Access Your Application

Once deployment completes:

1. Go to the Render dashboard
2. Click on **"immitracker-frontend"**
3. You'll see a URL like: `https://immitracker-frontend-XXXX.onrender.com`
4. Click the URL to open your live application!

The backend API will be available at: `https://immitracker-backend-XXXX.onrender.com`

## Important Notes

### Free Tier Limitations

- **Spin-down after inactivity**: Services automatically sleep after 15 minutes of no requests
- **Cold start time**: 30-60 seconds to wake up when accessed
- **Database retention**: 90 days on free tier PostgreSQL
- **Hours limit**: 750 hours/month (enough for one always-running service)

### Initial Data Load

On first deployment:
- The database will be initialized with the schema
- Sample data will be automatically loaded
- This may take 2-3 minutes on startup

### Environment Variables

All environment variables are configured in `render.yaml`:
- `DATABASE_URL`: Automatically set by Render
- `CORS_ORIGINS`: Set to allow all origins (`*`)
- `VITE_API_URL`: Automatically set to backend URL

### Checking Logs

To debug issues:
1. Go to Render dashboard
2. Click on a service
3. Click **"Logs"** tab to see real-time logs

## Post-Deployment Steps

### 1. Test the Application

Visit your frontend URL and verify:
- ✅ Dashboard loads
- ✅ Charts display data
- ✅ Filters work
- ✅ Province rankings show
- ✅ No console errors

### 2. Test the API

Visit your backend URL and check:
- `https://your-backend.onrender.com/` - Should show API info
- `https://your-backend.onrender.com/docs` - Interactive API documentation
- `https://your-backend.onrender.com/health` - Health check

### 3. Monitor Data Updates

The scheduler runs daily at 2 AM UTC to refresh data. Check logs to verify it runs successfully.

## Upgrading from Free Tier

If you want to eliminate cold starts and get better performance:

1. Go to service settings in Render
2. Upgrade to **"Starter"** plan ($7/month per service)
3. Benefits:
   - No sleep/cold starts
   - More RAM and CPU
   - Better performance

## Troubleshooting

### Service Won't Start

**Check logs for errors:**
- Database connection issues? Verify `DATABASE_URL` is set
- Build failures? Check Dockerfile syntax
- Port issues? Make sure backend uses port 8000, frontend port 80

### Database Migration Fails

**Manual migration:**
```bash
# From Render shell (click "Shell" tab in backend service)
python init_db.py
```

### Frontend Can't Connect to Backend

**Check CORS settings:**
- Verify `CORS_ORIGINS` includes your frontend URL
- Or set to `*` for testing (not recommended for production)

### Cold Starts Too Slow

**Options:**
1. Upgrade to paid tier ($7/month)
2. Use a ping service to keep it warm (e.g., UptimeRobot)
3. Accept the cold start for MVP/demo purposes

## Connecting Custom Domain (Optional)

1. Go to frontend service settings
2. Click **"Custom Domains"**
3. Add your domain (e.g., `immitracker.yourdomain.com`)
4. Update your DNS with the provided CNAME
5. Render will automatically provision SSL certificate

## Monitoring and Alerts

**Set up alerts:**
1. Go to service settings
2. Click **"Notifications"**
3. Add email or Slack webhook for deployment/crash alerts

## Next Steps

After deployment:
- [ ] Connect to real data sources (see main README)
- [ ] Set up custom domain
- [ ] Configure monitoring/alerts
- [ ] Review and optimize database queries
- [ ] Set up backup strategy for database

## Cost Summary

**Free Tier (Current Setup):**
- PostgreSQL database: Free (90 day retention)
- 3 services: Free (750 hours shared, services sleep after 15 min)
- **Total: $0/month**

**Starter Tier (Recommended for Production):**
- PostgreSQL database: $7/month
- Backend service: $7/month
- Frontend service: $7/month
- Scheduler: $7/month (or run as cron job in backend)
- **Total: ~$21-28/month**

## Support

- Render Documentation: https://render.com/docs
- Render Community: https://community.render.com
- GitHub Issues: Create an issue in this repository

---

**Deployment Date**: {date}
**Version**: 1.0 (MVP with sample data)
