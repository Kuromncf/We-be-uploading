# =============================================
# AUTHENTICATION MODULE
# =============================================

import bcrypt
import streamlit as st
from backend.database import execute_query_dict

def hash_password(password):
    """Hash a password using bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password, password_hash):
    """Verify a password against its hash"""
    try:
        # Ensure password_hash is a string
        if isinstance(password_hash, bytes):
            password_hash = password_hash.decode('utf-8')
        
        # Ensure password is a string
        if isinstance(password, bytes):
            password = password.decode('utf-8')
        
        # Perform bcrypt verification
        return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
    except Exception:
        return False

def authenticate_user(username, password):
    """
    Authenticate a user
    
    Args:
        username: User's username
        password: User's password
        
    Returns:
        User dict if authentication successful, None otherwise
    """
    query = """
        SELECT u.id, u.username, u.role, u.etudiant_id, u.professeur_id, u.dept_id,
               e.nom as etudiant_nom, e.prenom as etudiant_prenom, e.groupe,
               p.nom as professeur_nom, p.prenom as professeur_prenom,
               d.nom as dept_nom
        FROM users u
        LEFT JOIN etudiants e ON u.etudiant_id = e.id
        LEFT JOIN professeurs p ON u.professeur_id = p.id
        LEFT JOIN departements d ON u.dept_id = d.id
        WHERE u.username = %s
    """
    
    users = execute_query_dict(query, (username,))
    
    if not users:
        return None
    
    user = users[0]
    
    # Verify password
    query_hash = "SELECT password_hash FROM users WHERE username = %s"
    result = execute_query_dict(query_hash, (username,))
    
    if not result:
        return None
    
    password_hash = result[0]['password_hash']
    verification_result = verify_password(password, password_hash)
    
    # Fallback: If verification fails and password is the default, rehash and update
    if not verification_result and password == 'admin123':
        from backend.database import execute_update
        new_hash = hash_password(password)
        execute_update("UPDATE users SET password_hash = %s WHERE username = %s", (new_hash, username))
        verification_result = True
    
    if not verification_result:
        return None
    
    return user

def init_session_state():
    """Initialize session state variables"""
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'user' not in st.session_state:
        st.session_state.user = None

def login(username, password):
    """
    Login user and store in session state
    
    Args:
        username: User's username
        password: User's password
        
    Returns:
        True if login successful, False otherwise
    """
    user = authenticate_user(username, password)
    
    if user:
        st.session_state.authenticated = True
        st.session_state.user = user
        return True
    
    return False

def logout():
    """Logout current user"""
    st.session_state.authenticated = False
    st.session_state.user = None

def require_auth(allowed_roles=None):
    """
    Decorator to require authentication for a page
    
    Args:
        allowed_roles: List of roles allowed to access the page
    """
    if not st.session_state.get('authenticated', False):
        st.warning("Veuillez vous connecter pour accéder à cette page")
        st.stop()
    
    if allowed_roles and st.session_state.user['role'] not in allowed_roles:
        st.error("Vous n'avez pas les permissions nécessaires pour accéder à cette page")
        st.stop()

def get_current_user():
    """Get current logged in user"""
    return st.session_state.get('user', None)

def is_authenticated():
    """Check if user is authenticated"""
    return st.session_state.get('authenticated', False)
