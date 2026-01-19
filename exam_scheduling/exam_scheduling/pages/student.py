# =============================================
# STUDENT DASHBOARD
# =============================================

import streamlit as st
import pandas as pd
from backend import auth
from backend.queries import get_student_schedule

def show():
    """Show Student Dashboard"""
    user = auth.get_current_user()
    
    st.markdown("<h1>Espace Étudiant</h1>", unsafe_allow_html=True)
    
    if not user.get('etudiant_id'):
        st.error("Compte étudiant non lié à un dossier académique.")
        return

    st.subheader(f"Bienvenue, {user.get('etudiant_prenom')} {user.get('etudiant_nom')}")
    st.info(f"Groupe: {user.get('groupe', 'Non assigné')}")
    
    exams = get_student_schedule(user['etudiant_id'])
    
    if exams:
        df = pd.DataFrame(exams)
        
        # Format date
        df['Date'] = pd.to_datetime(df['date_heure']).dt.strftime('%d/%m/%Y')
        df['Heure'] = pd.to_datetime(df['date_heure']).dt.strftime('%H:%M')
        
        # Display visually nice cards or table
        for index, row in df.iterrows():
            with st.container():
                st.markdown(f"""
                <div style="padding: 15px; border-left: 5px solid #1E3A8A; background-color: #f8fafc; margin-bottom: 10px; border-radius: 5px;">
                    <h4 style="margin:0; color:#1E3A8A;">{row['module']}</h4>
                    <div style="display: flex; justify-content: space-between; margin-top: 10px;">
                        <span><strong>{row['Date']}</strong> à <strong>{row['Heure']}</strong></span>
                        <span>{row['duree_minutes']} min</span>
                    </div>
                    <div style="margin-top: 5px;">
                        <span>Salle: <strong>{row['salle']}</strong> ({row['salle_type']})</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.info("Aucun examen programmé pour le moment.")
