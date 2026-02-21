"""
Database Module
Stores and retrieves generated marketing content
"""

import sqlite3
import json
import bcrypt
import logging
import os
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)

# Database path - use the same database file
DB_PATH = Path(__file__).parent / "marketing_content.db"

# Ensure database directory exists
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

def init_database():
    """Initialize the database with required tables"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS content_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            content_type TEXT NOT NULL,
            tone TEXT NOT NULL,
            brand_keywords TEXT,
            brand_donts TEXT,
            user_input TEXT NOT NULL,
            generated_content TEXT NOT NULL,
            edited_content TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS brand_profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            profile_name TEXT NOT NULL,
            brand_keywords TEXT NOT NULL,
            brand_donts TEXT,
            preferred_tones TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
            UNIQUE(user_id, profile_name)
        )
    """)

    # Users table for authentication
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            full_name TEXT,
            role TEXT DEFAULT 'user',
            is_active BOOLEAN DEFAULT 1,
            reset_token TEXT,
            reset_token_expiry INTEGER,
            otp_code TEXT,
            otp_expiry INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP
        )
    """)

    # Sessions table for session management
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            session_token TEXT UNIQUE NOT NULL,
            expires_at TIMESTAMP NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    """)

    # Usage tracking table for API calls and costs
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usage_tracking (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            content_type TEXT,
            tokens_used INTEGER DEFAULT 0,
            cost_usd REAL DEFAULT 0.0,
            api_calls INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE SET NULL
        )
    """)
    
    # Add missing columns to existing tables (migrations)
    try:
        cursor.execute("ALTER TABLE users ADD COLUMN reset_token TEXT")
    except sqlite3.OperationalError:
        pass  # Column already exists

    try:
        cursor.execute("ALTER TABLE users ADD COLUMN reset_token_expiry INTEGER")
    except sqlite3.OperationalError:
        pass  # Column already exists

    try:
        cursor.execute("ALTER TABLE users ADD COLUMN otp_code TEXT")
    except sqlite3.OperationalError:
        pass  # Column already exists

    try:
        cursor.execute("ALTER TABLE users ADD COLUMN otp_expiry INTEGER")
    except sqlite3.OperationalError:
        pass  # Column already exists

    # Add user_id column to content_history if it doesn't exist
    try:
        cursor.execute("ALTER TABLE content_history ADD COLUMN user_id INTEGER REFERENCES users(id) ON DELETE CASCADE")
    except sqlite3.OperationalError:
        pass  # Column already exists

    # Add user_id column to brand_profiles if it doesn't exist
    try:
        cursor.execute("ALTER TABLE brand_profiles ADD COLUMN user_id INTEGER REFERENCES users(id) ON DELETE CASCADE")
    except sqlite3.OperationalError:
        pass  # Column already exists
    
    conn.commit()
    conn.close()

def save_generated_content(content_type, tone, brand_keywords, brand_donts, user_input, generated_content, user_id=None):
    """Save generated content to database with user association"""
    # Input validation and sanitization
    if not all([content_type, tone, user_input, generated_content]):
        raise ValueError("Required fields missing")

    # Limit field lengths to prevent database issues
    content_type = str(content_type)[:100]
    tone = str(tone)[:100]
    brand_keywords = str(brand_keywords or "")[:1000]
    brand_donts = str(brand_donts or "")[:1000]
    user_input = str(user_input)[:5000]
    generated_content = str(generated_content)[:10000]  # Reasonable limit for content

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO content_history
            (user_id, content_type, tone, brand_keywords, brand_donts, user_input, generated_content)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (user_id, content_type, tone, brand_keywords, brand_donts, user_input, generated_content))

        content_id = cursor.lastrowid
        conn.commit()

        logger.info(f"Content saved to database with ID: {content_id} for user_id: {user_id}")
        return content_id

    except sqlite3.Error as e:
        logger.error(f"Database error saving content: {str(e)}")
        raise ValueError("Failed to save content to database")
    finally:
        if 'conn' in locals():
            conn.close()

def update_content(content_id, edited_content):
    """Update edited content"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        UPDATE content_history
        SET edited_content = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (edited_content, content_id))
    
    conn.commit()
    conn.close()

def get_content_history(limit=20, user_id=None):
    """Get recent generated content, optionally filtered by user_id"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    if user_id:
        cursor.execute("""
            SELECT id, content_type, tone, brand_keywords, brand_donts, user_input, generated_content, edited_content, created_at
            FROM content_history
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT ?
        """, (user_id, limit))
    else:
        cursor.execute("""
            SELECT id, content_type, tone, brand_keywords, brand_donts, user_input, generated_content, edited_content, created_at
            FROM content_history
            ORDER BY created_at DESC
            LIMIT ?
        """, (limit,))
    
    results = cursor.fetchall()
    conn.close()
    
    return results

def get_content_by_id(content_id):
    """Get specific content by ID"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT id, content_type, tone, brand_keywords, brand_donts, user_input, generated_content, edited_content, created_at
        FROM content_history
        WHERE id = ?
    """, (content_id,))
    
    result = cursor.fetchone()
    conn.close()
    
    return result

def delete_content(content_id, user_id=None):
    """Delete content by ID, optionally verifying user ownership"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    if user_id:
        cursor.execute("DELETE FROM content_history WHERE id = ? AND user_id = ?", (content_id, user_id))
    else:
        cursor.execute("DELETE FROM content_history WHERE id = ?", (content_id,))
    
    conn.commit()
    deleted_rows = cursor.rowcount
    conn.close()
    
    return deleted_rows > 0

def delete_all_user_content(user_id):
    """Delete all content for a specific user"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM content_history WHERE user_id = ?", (user_id,))
    
    conn.commit()
    deleted_count = cursor.rowcount
    conn.close()
    
    logger.info(f"Deleted {deleted_count} content items for user_id: {user_id}")
    return deleted_count

def get_user_content_count(user_id):
    """Get the count of content items for a user"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM content_history WHERE user_id = ?", (user_id,))
    
    count = cursor.fetchone()[0]
    conn.close()
    
    return count

def save_brand_profile(profile_name, brand_keywords, brand_donts, preferred_tones):
    """Save brand profile"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT INTO brand_profiles
            (profile_name, brand_keywords, brand_donts, preferred_tones)
            VALUES (?, ?, ?, ?)
        """, (profile_name, brand_keywords, brand_donts, json.dumps(preferred_tones)))
        
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        conn.close()
        return False

def get_brand_profiles():
    """Get all brand profiles"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT profile_name, brand_keywords, brand_donts, preferred_tones FROM brand_profiles")
    
    results = cursor.fetchall()
    conn.close()
    
    return results

def get_brand_profile(profile_name):
    """Get specific brand profile"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT brand_keywords, brand_donts, preferred_tones
        FROM brand_profiles
        WHERE profile_name = ?
    """, (profile_name,))
    
    result = cursor.fetchone()
    conn.close()
    
    return result

# User Management Functions
def create_user(username, email, password, full_name=None, role='user'):
    """Create a new user"""
    # Hash the password
    password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO users (username, email, password_hash, full_name, role)
            VALUES (?, ?, ?, ?, ?)
        """, (username, email, password_hash, full_name, role))

        user_id = cursor.lastrowid
        conn.commit()

        return user_id

    except sqlite3.IntegrityError as e:
        if 'username' in str(e):
            raise ValueError("Username already exists")
        elif 'email' in str(e):
            raise ValueError("Email already exists")
        else:
            raise ValueError("User creation failed")
    except sqlite3.Error as e:
        raise ValueError(f"Database error: {str(e)}")
    finally:
        if 'conn' in locals():
            conn.close()

def get_user_by_username(username):
    """Get user by username"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, username, email, password_hash, full_name, role, is_active, created_at, last_login
        FROM users
        WHERE username = ? AND is_active = 1
    """, (username,))

    result = cursor.fetchone()
    conn.close()

    if result:
        return {
            'id': result[0],
            'username': result[1],
            'email': result[2],
            'password_hash': result[3],
            'full_name': result[4],
            'role': result[5],
            'is_active': result[6],
            'created_at': result[7],
            'last_login': result[8]
        }
    return None

def get_user_by_email(email):
    """Get user by email"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, username, email, password_hash, full_name, role, is_active, created_at, last_login
        FROM users
        WHERE email = ? AND is_active = 1
    """, (email,))

    result = cursor.fetchone()
    conn.close()

    if result:
        return {
            'id': result[0],
            'username': result[1],
            'email': result[2],
            'password_hash': result[3],
            'full_name': result[4],
            'role': result[5],
            'is_active': result[6],
            'created_at': result[7],
            'last_login': result[8]
        }
    return None

def update_user_last_login(user_id):
    """Update user's last login timestamp"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE users
        SET last_login = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (user_id,))

    conn.commit()
    conn.close()

def get_all_users():
    """Get all active users"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, username, email, full_name, role, created_at, last_login
        FROM users
        WHERE is_active = 1
        ORDER BY created_at DESC
    """)

    results = cursor.fetchall()
    conn.close()

    return results

# Session Management Functions
def create_session(user_id, session_token, expires_at):
    """Create a new session"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO sessions (user_id, session_token, expires_at)
            VALUES (?, ?, ?)
        """, (user_id, session_token, expires_at))

        session_id = cursor.lastrowid
        conn.commit()

        return session_id

    except sqlite3.Error as e:
        raise ValueError(f"Session creation failed: {str(e)}")
    finally:
        if 'conn' in locals():
            conn.close()

def get_session_by_token(session_token):
    """Get session by token"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT s.id, s.user_id, s.session_token, s.expires_at, s.created_at,
               u.username, u.email, u.full_name, u.role
        FROM sessions s
        JOIN users u ON s.user_id = u.id
        WHERE s.session_token = ? AND s.expires_at > CURRENT_TIMESTAMP AND u.is_active = 1
    """, (session_token,))

    result = cursor.fetchone()
    conn.close()

    if result:
        return {
            'session_id': result[0],
            'user_id': result[1],
            'session_token': result[2],
            'expires_at': result[3],
            'created_at': result[4],
            'username': result[5],
            'email': result[6],
            'full_name': result[7],
            'role': result[8]
        }
    return None

def delete_session(session_token):
    """Delete a session"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM sessions WHERE session_token = ?", (session_token,))

    conn.commit()
    conn.close()

def cleanup_expired_sessions():
    """Clean up expired sessions"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM sessions WHERE expires_at <= CURRENT_TIMESTAMP")

    deleted_count = cursor.rowcount
    conn.commit()
    conn.close()

    return deleted_count

# Usage Tracking Functions
def track_usage(user_id, content_type, tokens_used=0, cost_usd=0.0):
    """Track API usage"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO usage_tracking (user_id, content_type, tokens_used, cost_usd)
            VALUES (?, ?, ?, ?)
        """, (user_id, content_type, tokens_used, cost_usd))

        usage_id = cursor.lastrowid
        conn.commit()

        return usage_id

    except sqlite3.Error as e:
        raise ValueError(f"Usage tracking failed: {str(e)}")
    finally:
        if 'conn' in locals():
            conn.close()

def get_user_usage(user_id, days=30):
    """Get usage statistics for a user"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            COUNT(*) as total_requests,
            SUM(tokens_used) as total_tokens,
            SUM(cost_usd) as total_cost,
            MAX(created_at) as last_request
        FROM usage_tracking
        WHERE user_id = ? AND created_at >= datetime('now', '-{} days')
    """.format(days), (user_id,))

    result = cursor.fetchone()
    conn.close()

    if result:
        return {
            'total_requests': result[0] or 0,
            'total_tokens': result[1] or 0,
            'total_cost': result[2] or 0.0,
            'last_request': result[3]
        }
    return {'total_requests': 0, 'total_tokens': 0, 'total_cost': 0.0, 'last_request': None}

def get_usage_stats(days=30):
    """Get global usage statistics"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            COUNT(*) as total_requests,
            SUM(tokens_used) as total_tokens,
            SUM(cost_usd) as total_cost,
            COUNT(DISTINCT user_id) as active_users
        FROM usage_tracking
        WHERE created_at >= datetime('now', '-{} days')
    """.format(days))

    result = cursor.fetchone()
    conn.close()

    if result:
        return {
            'total_requests': result[0] or 0,
            'total_tokens': result[1] or 0,
            'total_cost': result[2] or 0.0,
            'active_users': result[3] or 0
        }
    return {'total_requests': 0, 'total_tokens': 0, 'total_cost': 0.0, 'active_users': 0}

# Copy Action Tracking Functions
def track_copy_action(user_id, content_id=None, content_type=None):
    """Track when a user copies content to clipboard"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        # Create copy_actions table if it doesn't exist
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS copy_actions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                content_id INTEGER,
                content_type TEXT,
                copied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
                FOREIGN KEY (content_id) REFERENCES content_history (id) ON DELETE SET NULL
            )
        """)

        cursor.execute("""
            INSERT INTO copy_actions (user_id, content_id, content_type)
            VALUES (?, ?, ?)
        """, (user_id, content_id, content_type))

        copy_id = cursor.lastrowid
        conn.commit()

        logger.info(f"Copy action tracked: user_id={user_id}, content_id={content_id}")
        return copy_id

    except sqlite3.Error as e:
        logger.error(f"Copy action tracking failed: {str(e)}")
        return None
    finally:
        if 'conn' in locals():
            conn.close()

def get_user_copy_count(user_id, days=30):
    """Get the number of copy actions for a user"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*) as copy_count
        FROM copy_actions
        WHERE user_id = ? AND copied_at >= datetime('now', '-{} days')
    """.format(days), (user_id,))

    result = cursor.fetchone()
    conn.close()

    return result[0] if result else 0

# Password Reset Functions
def generate_reset_token(username):
    """Generate a reset token for password recovery"""
    import secrets
    import time
    
    user = get_user_by_username(username)
    if not user:
        return None
    
    # Generate a secure random token
    reset_token = secrets.token_urlsafe(32)
    token_expiry = int(time.time()) + (3600)  # Token valid for 1 hour
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE users 
            SET reset_token = ?, reset_token_expiry = ?
            WHERE id = ?
        """, (reset_token, token_expiry, user['id']))
        
        conn.commit()
        conn.close()
        
        return reset_token
    except Exception as e:
        logger.error(f"Failed to generate reset token: {str(e)}")
        return None

def verify_reset_token(username, reset_token):
    """Verify if the reset token is valid"""
    import time
    
    user = get_user_by_username(username)
    if not user:
        return False
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT reset_token, reset_token_expiry 
            FROM users 
            WHERE id = ?
        """, (user['id'],))
        
        result = cursor.fetchone()
        conn.close()
        
        if result and result[0] == reset_token:
            # Check if token is still valid
            current_time = int(time.time())
            if current_time < result[1]:
                return True
        
        return False
    except Exception as e:
        logger.error(f"Failed to verify reset token: {str(e)}")
        return False

def reset_password(username, reset_token=None, new_password=None, skip_token_verification=False):
    """Reset user password with valid token or skip verification if OTP verified"""
    import time

    # Verify token first unless skipping verification (for OTP-based reset)
    if not skip_token_verification and not verify_reset_token(username, reset_token):
        return False

    # Validate new password
    if not new_password:
        return False

    # Hash new password
    password_hash = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    user = get_user_by_username(username)
    if not user:
        return False

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE users
            SET password_hash = ?, reset_token = NULL, reset_token_expiry = NULL, updated_at = ?
            WHERE id = ?
        """, (password_hash, datetime.now(), user['id']))

        conn.commit()
        conn.close()

        return True
    except Exception as e:
        logger.error(f"Failed to reset password: {str(e)}")
        return False

# OTP Functions
def generate_and_store_otp(username):
    """Generate OTP and store it in database"""
    import random
    import time
    
    user = get_user_by_username(username)
    if not user:
        logger.error(f"User '{username}' not found for OTP generation")
        return None, None
    
    # Generate 6-digit OTP
    otp_code = str(random.randint(100000, 999999))
    otp_expiry = int(time.time()) + 600  # OTP valid for 10 minutes
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE users 
            SET otp_code = ?, otp_expiry = ?
            WHERE id = ?
        """, (otp_code, otp_expiry, user['id']))
        
        conn.commit()
        conn.close()
        
        logger.info(f"OTP generated and stored for user '{username}': {otp_code} (expires at {otp_expiry})")
        return otp_code, user['email']
    except Exception as e:
        logger.error(f"Failed to generate OTP for user '{username}': {str(e)}")
        return None, None

def verify_otp(username, otp_code):
    """Verify if the OTP is valid"""
    import time
    
    user = get_user_by_username(username)
    if not user:
        logger.error(f"User '{username}' not found for OTP verification")
        return False
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT otp_code, otp_expiry 
            FROM users 
            WHERE id = ?
        """, (user['id'],))
        
        result = cursor.fetchone()
        conn.close()
        
        if not result:
            logger.error(f"No OTP found for user '{username}'")
            return False
        
        stored_otp = result[0]
        otp_expiry = result[1]
        
        # Ensure both are strings for comparison
        stored_otp_str = str(stored_otp) if stored_otp else None
        input_otp_str = str(otp_code).strip()
        
        logger.debug(f"OTP Verification - Stored: {stored_otp_str}, Input: {input_otp_str}")
        
        if not stored_otp_str:
            logger.error(f"No OTP code stored for user '{username}'")
            return False
        
        # Check if OTP matches (case-insensitive comparison)
        if stored_otp_str.strip() != input_otp_str:
            logger.error(f"OTP mismatch for user '{username}' - stored: {stored_otp_str}, input: {input_otp_str}")
            return False
        
        # Check if OTP is still valid (has not expired)
        if otp_expiry is None:
            logger.error(f"OTP expiry not set for user '{username}'")
            return False
        
        current_time = int(time.time())
        otp_expiry_int = int(otp_expiry)
        
        if current_time >= otp_expiry_int:
            logger.error(f"OTP expired for user '{username}' - current: {current_time}, expiry: {otp_expiry_int}")
            return False
        
        logger.info(f"OTP verified successfully for user '{username}'")
        return True
        
    except Exception as e:
        logger.error(f"Failed to verify OTP for user '{username}': {str(e)}")
        return False

def clear_otp(username):
    """Clear OTP after successful verification"""
    user = get_user_by_username(username)
    if not user:
        return False
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE users 
            SET otp_code = NULL, otp_expiry = NULL
            WHERE id = ?
        """, (user['id'],))
        
        conn.commit()
        conn.close()
        
        return True
    except Exception as e:
        logger.error(f"Failed to clear OTP: {str(e)}")
        return False

# Initialize database on module import
init_database()
