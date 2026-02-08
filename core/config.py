import os


DATABASE_URL = "postgresql://user:password@localhost:5432/blogs"
MONGO_URL = "mongodb://localhost:27017"

JWT_SECRET_KEY = "BURHAN_SECRETS"
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_MINUTES=60


# OAuth - Google
GOOGLE_CLIENT_ID = "1008610997337-hcj6bgg0fp5bu0i9lf62m3kfabpq1ppo.apps.googleusercontent.com"
GOOGLE_CLIENT_SECRET = "???3@$%@#"
GOOGLE_REDIRECT_URI = "http://localhost:8000/auth/google/callback"

# OAuth - Facebook
FACEBOOK_CLIENT_ID = "your_facebook_client_id"
FACEBOOK_CLIENT_SECRET = "your_facebook_client_secret"
FACEBOOK_REDIRECT_URI = "http://localhost:8000/auth/facebook/callback"

# OAuth - X
X_CLIENT_ID = "your_x_client_id"
X_CLIENT_SECRET = "your_x_client_secret"
X_REDIRECT_URI = "http://localhost:8000/auth/x/callback"


# 2FA / TOTP
TOTP_ENCRYPTION_KEY = os.getenv("TOTP_ENCRYPTION_KEY", "default_totp_encryption_key_32b")
TOTP_ISSUER_NAME = os.getenv("TOTP_ISSUER_NAME", "MyBlogApp")

# Optional: frontend origin (if you need CORS / JS origin checks)
FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")


# Email Configuration (for Gmail SMTP)
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_EMAIL = os.getenv("SMTP_EMAIL", "your-email@gmail.com")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "your-app-password")  # Use App Password, not regular password
