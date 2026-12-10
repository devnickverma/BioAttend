from resemblyzer import VoiceEncoder, preprocess_wav
import numpy as np
import io
import librosa
import streamlit as st


@st.cache_resource
def load_voice_encoder():
    return VoiceEncoder()


def get_voice_embedding(audio_bytes):
    # Added fallback: guard against empty audio input
    if not audio_bytes:
        st.warning('No audio data received.')
        return None
    try:
        encoder = load_voice_encoder()

        audio, sr = librosa.load(io.BytesIO(audio_bytes), sr=16000)
        # Added fallback: handle silent or too-short audio clips before embedding
        if audio is None or len(audio) == 0:
            st.warning('Audio clip is empty or silent.')
            return None
        wav = preprocess_wav(audio)
        if wav is None or len(wav) < 1600:
            st.warning('Audio clip is too short or silent. Please speak clearly and try again.')
            return None
        embedding = encoder.embed_utterance(wav)
        return embedding.tolist()
    except Exception:
        st.error('Voice recognition error: could not process the audio clip.')
        return None


def identify_speaker(new_embedding, candidates_dict, threshold=0.65):
    if new_embedding is None or not candidates_dict:
        return None, 0.0

    best_sid = None
    best_score = -1.0

    for sid, stored_embedding in candidates_dict.items():
        if stored_embedding:
            similarity = np.dot(new_embedding, stored_embedding)
            if similarity > best_score:
                best_score = similarity
                best_sid = sid

    if best_score >= threshold:
        return best_sid, best_score

    return None, best_score


def process_bulk_audio(audio_bytes, candidates_dict, threshold=0.65):
    # Added fallback: guard against empty audio or missing candidates
    if not audio_bytes or not candidates_dict:
        return {}
    try:
        encoder = load_voice_encoder()

        audio, sr = librosa.load(io.BytesIO(audio_bytes), sr=16000)
        # Added fallback: return empty results if audio is silent or empty
        if audio is None or len(audio) == 0:
            st.warning('Recorded audio is empty or silent.')
            return {}
        segments = librosa.effects.split(audio, top_db=30)

        identified_results = {}

        for start, end in segments:
            if (end - start) < sr * 0.5:
                continue
            segment_audio = audio[start:end]
            wav = preprocess_wav(segment_audio)
            # Added fallback: skip segments that become too short after silence trimming
            if wav is None or len(wav) < 1600:
                continue
            embedding = encoder.embed_utterance(wav)

            sid, score = identify_speaker(embedding, candidates_dict, threshold)

            if sid:
                if sid not in identified_results or score > identified_results[sid]:
                    identified_results[sid] = score

        return identified_results
    except Exception:
        st.error('Bulk audio processing error: please try recording again.')
        return {}
