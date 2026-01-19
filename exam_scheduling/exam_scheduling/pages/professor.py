# =============================================
# PROFESSOR DASHBOARD
# =============================================

import streamlit as st
import pandas as pd
from backend import auth
from backend.queries import get_professor_schedule

def show():
    """Show Professor Dashboard"""
    user = auth.get_current_user()
    
    st.markdown("<h1>Espace Professeur</h1>", unsafe_allow_html=True)
    
    if not user.get('professeur_id'):
        st.error("Compte non lié à un profil professeur.")
        return

    st.subheader(f"Prof. {user.get('professeur_prenom')} {user.get('professeur_nom')}")
    
    schedule = get_professor_schedule(user['professeur_id'])
    
    if schedule:
        df = pd.DataFrame(schedule)
        
        # Formatting
        df['Date'] = pd.to_datetime(df['date_heure']).dt.strftime('%d/%m/%Y')
        df['Heure'] = pd.to_datetime(df['date_heure']).dt.strftime('%H:%M')
        
        st.info(f"Vous avez {len(df)} surveillances programmées.")
        
        st.dataframe(
            df[['Date', 'Heure', 'module', 'salle', 'nb_etudiants', 'formation']],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Aucune surveillance assignée pour le moment.")
