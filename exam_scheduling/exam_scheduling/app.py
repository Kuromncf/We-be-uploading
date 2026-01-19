# =============================================
# MAIN APPLICATION - LOGIN & ROUTING
# =============================================

import streamlit as st
from backend import auth, database
import config

# Initialize session state
auth.init_session_state()

# Page configuration
st.set_page_config(
    page_title=config.APP_CONFIG['page_title'],
    page_icon=config.APP_CONFIG['page_icon'],
    layout=config.APP_CONFIG['layout'],
    initial_sidebar_state=config.APP_CONFIG['initial_sidebar_state']
)

# Custom CSS for professional styling
def load_custom_css():
    st.markdown("""
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/7.0.1/css/all.min.css" integrity="sha512-2SwdPD6INVrV/lHTZbO2nodKhrnDdJK9/kg2XD1r9uGqPo1cUbujc+IYdlYdEErWNu69gVcYgdxlmVmzTWnetw==" crossorigin="anonymous" referrerpolicy="no-referrer" />
    
    <style>
    /* Professional color scheme */
    :root {
        --primary-color: #059669; /* Green */
        --secondary-color: #1E3A8A; /* Blue */
        --success-color: #059669;
        --danger-color: #DC2626;
    }
    
    /* Hide
    /* Streamlit App - Exam Scheduling # Updated configuration & navigation */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    [data-testid="stSidebarNav"] {display: none;}
    [data-testid="stSidebarCollapsedControl"] {display: none;}
    section[data-testid="stSidebar"] {display: none;}
    
    /* Reduce padding to maximize space (Adjusted for visibility) */
    .block-container {
        padding-top: 3rem !important;
        padding-bottom: 1rem !important;
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }
    
    /* Login page styling */
    .login-container {
        max-width: 400px;
        margin: 100px auto;
        padding: 40px;
        background: white;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    .login-header {
        text-align: center;
        color: #059669; /* Primary Green */
        margin-bottom: 30px;
    }
    
    .login-header h1 {
        font-size: 28px;
        font-weight: 600;
        margin-bottom: 10px;
    }
    
    .login-header p {
        color: #1E3A8A; /* Secondary Blue */
        font-size: 16px;
    }
    
    /* Dashboard styling */
    .metric-card {
        background: white;
        padding: 20px;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
        border-left: 4px solid #059669; /* Primary Green */
    }
    
    .metric-value {
        font-size: 32px;
        font-weight: 700;
        color: #059669; /* Primary Green */
    }
    
    .metric-label {
        font-size: 14px;
        color: #1E3A8A; /* Secondary Blue */
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    /* Table styling */
    .dataframe {
        font-size: 14px;
    }
    
    .dataframe th {
        background-color: #059669 !important; /* Primary Green */
        color: white !important;
        font-weight: 600 !important;
    }
    
    /* Button styling */
    .stButton > button {
        background-color: #059669; /* Primary Green */
        color: white;
        font-weight: 500;
        border-radius: 6px;
        padding: 10px 24px;
        border: none;
    }
    
    .stButton > button:hover {
        background-color: #047857; /* Darker Green */
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background-color: #F8FAFC;
    }
    
    /* Alert styling */
    .element-container .stAlert {
        border-radius: 6px;
    }
    
    /* Icon styling adjustments */
    i {
        margin-right: 8px;
    }
    
    </style>
    """, unsafe_allow_html=True)

load_custom_css()

def show_login_page():
    """Display login page"""
    
    # Center the login form
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("""
        <div class="login-header">
            <h1>Plateforme d'Optimisation des Examens</h1>
            <p>Système de Gestion des Emplois du Temps</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Login form
        with st.form("login_form"):
            username = st.text_input("Nom d'utilisateur", placeholder="Entrez votre identifiant")
            password = st.text_input("Mot de passe", type="password", placeholder="Entrez votre mot de passe")
            
            submit = st.form_submit_button("Se Connecter", use_container_width=True)
            
            if submit:
                if username and password:
                    if auth.login(username, password):
                        st.success("Connexion réussie !")
                        st.rerun()
                    else:
                        st.error("Identifiants incorrects")
                else:
                    st.warning("Veuillez remplir tous les champs")
        
        # Help text
        
        st.markdown("""
        <div style="text-align: center; color: #64748B; font-size: 14px;">
            <p>Sytème d'authentification sécurisé</p>
        </div>
        """, unsafe_allow_html=True)

def show_dashboard():
    """Display appropriate dashboard based on user role"""
    user = auth.get_current_user()
    
    # Top Header with Logout (Left) & User Info (Right)
    head_col1, head_col2, head_col3 = st.columns([2, 6, 2.5])
    
    with head_col1:
        if st.button("Déconnexion", key="top_logout", use_container_width=False):
            auth.logout()
            st.rerun()
            
    with head_col3:
        role_name = config.ROLES.get(user['role'], user['role'])
        
        # User Info (Compacted)
        st.markdown(f"""
        <div style='text-align: right; line-height: 1.1;'>
            <div style='font-size: 0.9rem; margin-bottom: 2px;'><b>{user['username']}</b></div>
            <div style='color: var(--secondary-color); font-size: 0.75rem;'>{role_name}</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Compact separator
    st.markdown("<hr style='margin: 5px 0 15px 0;'>", unsafe_allow_html=True)
    
    # Route to appropriate dashboard
    if user['role'] == 'vice_doyen':
        from pages import vice_doyen
        vice_doyen.show()
    elif user['role'] == 'admin':
        from pages import exam_admin
        exam_admin.show()
    elif user['role'] == 'chef_dept':
        from pages import chef_dept
        chef_dept.show()
    elif user['role'] == 'student':
        from pages import student
        student.show()
    elif user['role'] == 'professor':
        from pages import professor
        professor.show()
    else:
        st.error("Rôle non reconnu")

# Main app logic
def main():
    """Main application entry point"""
    
    # Test database connection
    if not database.test_connection():
        st.error("Impossible de se connecter à la base de données PostgreSQL")
        st.info("Vérifiez que PostgreSQL est en cours d'exécution et que les identifiants dans config.py sont corrects")
        st.stop()
    
    # Show login or dashboard based on authentication state
    if auth.is_authenticated():
        show_dashboard()
    else:
        show_login_page()

if __name__ == "__main__":
    main()
