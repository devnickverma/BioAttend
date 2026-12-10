import time
import streamlit as st
from src.database.db import enroll_student_to_subject, get_student_subjects
from src.database.config import supabase


@st.dialog("Enroll in Subject")
def enroll_dialog():
    student_id = st.session_state.student_data['student_id']

    all_subjects = (
        supabase.table('subjects')
        .select('subject_id, name, subject_code, section')
        .execute()
        .data
        or []
    )
    enrolled_rows = get_student_subjects(student_id) or []
    enrolled_ids = {row['subject_id'] for row in enrolled_rows}
    available_subjects = [s for s in all_subjects if s['subject_id'] not in enrolled_ids]

    if not available_subjects:
        st.info("You are already enrolled in all available subjects.")
        return

    selected_subject = st.selectbox(
        "Select a Subject",
        options=available_subjects,
        format_func=lambda s: f"{s['name']} ({s['subject_code']} - {s.get('section') or 'N/A'})",
    )

    join_code = st.text_input('Or enter Subject Code manually (optional)', placeholder='Eg. CS101')

    if st.button('Enroll now', type='primary', width='stretch'):
        code = join_code.strip()
        if code:
            res = supabase.table('subjects').select('subject_id, name, subject_code').eq('subject_code', code).execute()
            if not res.data:
                st.warning('No subject found with that code')
                return
            subject = res.data[0]
            check = (
                supabase.table('subject_students')
                .select('*')
                .eq('subject_id', subject['subject_id'])
                .eq('student_id', student_id)
                .execute()
            )
            if check.data:
                st.warning('You are already enrolled in this program')
                return
            target_subject_id = subject['subject_id']
        else:
            target_subject_id = selected_subject['subject_id']

        enroll_student_to_subject(student_id, target_subject_id)
        st.success('Succesfully enrolled!')
        time.sleep(1)
        st.rerun()
