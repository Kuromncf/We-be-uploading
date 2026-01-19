# =============================================
# CHEF DE DÉPARTEMENT DASHBOARD
# =============================================

import streamlit as st
import pandas as pd
from backend.queries import (
    get_department_statistics, 
    get_latest_schedule_metadata, 
    get_validation_state,
    update_validation_state
)
from backend.auth import get_current_user

def show():
    """Show Chef de Département Dashboard"""
    
    user = get_current_user()
    dept_id = user.get('dept_id')
    dept_name = user.get('dept_nom', 'N/A')
    
    st.markdown(f"<h1>Chef de Département - {dept_name}</h1>", unsafe_allow_html=True)
    
    # ----------------------------------------------------
    # VALIDATION SECTION
    # ----------------------------------------------------
    st.markdown("### Validation de l'Emploi du Temps", unsafe_allow_html=True)
    
    latest_meta = get_latest_schedule_metadata()
    if latest_meta:
        # Check validation status for this department
        val_status = get_validation_state(latest_meta['id'], dept_id=dept_id, role='CHEF_DEPT')
        current_status = val_status[0]['status'] if val_status else 'PENDING'
        
        # Display Status Banner
        if current_status == 'VALIDATED':
            st.success("VOUS AVEZ VALIDÉ L'EMPLOI DU TEMPS POUR VOTRE DÉPARTEMENT.")
        elif current_status == 'INVALIDATED':
            st.error("VOUS AVEZ REJETÉ L'EMPLOI DU TEMPS.")
        else:
            st.warning("ACTION REQUISE : Veuillez examiner et valider l'emploi du temps.")

        # Validation Controls
        with st.expander("Actions de Validation", expanded=(current_status == 'PENDING')):
            with st.form("validation_form"):
                st.write("Veuillez examiner les statistiques ci-dessous avant de prendre une décision.")
                comment = st.text_area("Commentaire (Optionnel)", placeholder="Raisons du rejet ou remarques...")
                
                col_val1, col_val2 = st.columns(2)
                with col_val1:
                     submit_valid = st.form_submit_button("Valider", type="primary", use_container_width=True)
                with col_val2:
                     submit_invalid = st.form_submit_button("Rejeter", use_container_width=True)
                
                if submit_valid:
                    if update_validation_state(latest_meta['id'], 'CHEF_DEPT', 'VALIDATED', dept_id=dept_id, comment=comment, user_id=user['id']):
                        st.success("Département validé avec succès !")
                        st.rerun()
                    else:
                         st.error("Erreur lors de la validation.")
                         
                if submit_invalid:
                     if update_validation_state(latest_meta['id'], 'CHEF_DEPT', 'INVALIDATED', dept_id=dept_id, comment=comment, user_id=user['id']):
                        st.error("Département invalidé.")
                        st.rerun()
                     else:
                        st.error("Erreur lors de l'invalidation.")
    else:
        st.info("Aucun emploi du temps n'a été généré pour le moment.")

    st.markdown("---")
    st.markdown("### Statistiques et Planification")
    
    try:
        # Get department-specific stats
        dept_stats = get_department_statistics(dept_id)
        
        if dept_stats :
            stats = dept_stats[0]
            
            # KPIs
            st.markdown("### Indicateurs du Département", unsafe_allow_html=True)
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Examens", stats.get('total_exams', 0))
            with col2:
                st.metric("Étudiants", stats.get('total_students', 0))
            with col3:
                st.metric("Blocs", stats.get('total_blocs', 0))
            with col4:
                st.metric("Professeurs", stats.get('professors_assigned', 0))
            
            st.markdown("---")
            
            # Detailed information
            st.info(f"""
            **Département:** {stats['departement']}  
            **Total Examens:** {stats['total_exams']}  
            **Total Étudiants Planifiés:** {stats['total_students']}  
            **Professeurs Assignés:** {stats['professors_assigned']}  
            **Blocs d'Examen:** {stats['total_blocs']}
            """)
            
        else:
            st.warning("Aucune donnée disponible pour votre département")
    
    except Exception as e:
        st.error(f"Erreur lors du chargement des données: {e}")
