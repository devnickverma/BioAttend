import streamlit as st
from src.database.db import enroll_student_to_subject
from src.database.config import supabase
from PIL import Image
import time


@st.dialog("Capture or upload photos")
def add_photos_dialog():

    st.write('Add classroom photos to scan for attendance')

    if 'photo_tab' not in st.session_state:
        st.session_state.photo_tab = 'camera'

    t1, t2 = st.columns(2)

    with t1:
        type_camera = "primary" if st.session_state.photo_tab == 'camera' else 'tertiary'
        if st.button('Camera', type=type_camera, width='stretch'):
            st.session_state.photo_tab = 'camera'



    with t2:
        type_upload = "primary" if st.session_state.photo_tab == 'upload' else 'tertiary'
        if st.button('Upload photos', type=type_upload, width='stretch'):
            st.session_state.photo_tab = 'upload'

    if st.session_state.photo_tab == 'camera':
        cam_photo = st.camera_input('Take Snapshot', key='dialog_cam')
        if cam_photo:
            # Added fallback: convert to 8-bit RGB and handle unreadable camera images safely
            try:
                st.session_state.attendance_images.append(Image.open(cam_photo).convert('RGB'))
                st.toast('Photo Captured')
                st.rerun()
            except Exception:
                st.error('Could not read the captured photo. Please try again.')


    if st.session_state.photo_tab == 'upload':
        uploaded_files = st.file_uploader( 'choose image files', type=['jpg', 'png', 'jpeg' ], accept_multiple_files=True, key='dialog_upload')

        if uploaded_files:
            # Added fallback: convert each uploaded image to RGB and catch corrupted/unsupported files
            added_any = False
            for f in uploaded_files:
                try:
                    st.session_state.attendance_images.append(Image.open(f).convert('RGB'))
                    added_any = True
                except Exception:
                    st.error(f"Could not open '{getattr(f, 'name', 'uploaded file')}' as a valid image.")
            if added_any:
                st.toast('Photo Uploaded Successfully')
                st.rerun()

    st.divider()
    if st.button('Done', type='primary', width='stretch'):
        st.rerun()
