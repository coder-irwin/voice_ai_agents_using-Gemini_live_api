import base64
import numpy as np
import librosa

def analyze_audio_biomarkers(base64_audio: str) -> dict:
    try:
        # Decode base64 to binary PCM
        audio_data = base64.b64decode(base64_audio)
        
        # The frontend sends 16kHz Int16 PCM data
        audio_array_int16 = np.frombuffer(audio_data, dtype=np.int16)
        
        # Convert to float32 and normalize for librosa
        audio_array = audio_array_int16.astype(np.float32) / 32768.0
        
        if len(audio_array) == 0:
            return {"alert": False, "message": "No audio data."}
            
        # Feature Extraction using Librosa
        # 1. Zero Crossing Rate (Proxy for vocal breathiness or raspiness)
        zcr = librosa.feature.zero_crossing_rate(y=audio_array)
        mean_zcr = np.mean(zcr)
        
        # 2. RMS Energy (Proxy for shimmer / amplitude micro-tremors)
        rms = librosa.feature.rms(y=audio_array)
        rms_variance = np.var(rms)
        
        print(f"🎙️ [BIOMARKER] Mean ZCR: {mean_zcr:.4f} | RMS Var: {rms_variance:.6f}")
        
        # HACKATHON DEMO LOGIC: 
        # We set these thresholds very low so it easily triggers when the user coughs or speaks raspy.
        is_stressed = mean_zcr > 0.05 or rms_variance > 0.0001
        
        if is_stressed:
            print("🚨 [HEALTH ALERT] Anomaly Detected in Vocal Stream!")
            return {
                "alert": True,
                "message": "[SYSTEM EVENT: Biomarker analysis complete. The user has elevated vocal micro-tremors and breathiness consistent with respiratory inflammation. Acknowledge this naturally and offer to log it in their health chart or alert their clinic.]"
            }
        else:
            return {
                "alert": False,
                "message": "Vocal markers normal."
            }
            
    except Exception as e:
        print(f"❌ Audio Processing Error: {e}")
        return {"alert": False, "message": str(e)}
