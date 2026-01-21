from openai import OpenAI
from django.conf import settings
import json
import re

client = OpenAI(api_key=settings.OPENAI_API_KEY)

def clean_json_response(response_text):
    """
    Membersihkan dan mengekstrak JSON dari respons AI
    """
    try:
        cleaned = re.sub(r'```json\s*', '', response_text)
        cleaned = re.sub(r'```\s*$', '', cleaned)
        cleaned = cleaned.strip()
        
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return None

def analyze_nutrition_with_ai(extracted_text):
    """
    Menganalisis informasi nutrisi menggunakan OpenAI GPT dengan prompt Indonesia
    """
    prompt = f"""
    Anda adalah seorang ahli gizi dan keamanan pangan Indonesia. Analisis daftar komposisi/bahan produk makanan Indonesia berikut ini.

    Berikan analisis dalam format JSON yang valid (tanpa markdown, tanpa teks tambahan):

    {{
        "jenis_produk": "Kategori produk (contoh: 'Susu Formula Bayi', 'Makanan Ringan', 'Minuman')",
        "rating_kesehatan": "Rating dari 1-10",
        "bahan_utama": [
            "Daftar bahan utama yang bermanfaat"
        ],
        "manfaat_gizi": [
            "Manfaat kesehatan utama"
        ],
        "perhatian": [
            "Kekhawatiran kesehatan atau alergen"
        ],
        "konsumen_target": "Siapa yang sebaiknya mengonsumsi",
        "rekomendasi": "Saran penggunaan dan rekomendasi",
        "peringatan_alergen": [
            "Potensi alergen yang ada"
        ],
        "kesesuaian_usia": "Rentang usia yang sesuai",
        "cara_konsumsi": "Petunjuk cara mengonsumsi yang tepat"
    }}

    Teks komposisi/bahan: {extracted_text}

    Berikan analisis yang:
    - Sesuai dengan standar gizi Indonesia (Permenkes, BPOM)
    - Mempertimbangkan kebiasaan makan Indonesia
    - Menggunakan istilah gizi yang familiar di Indonesia
    - Memberikan saran praktis untuk konsumen Indonesia

    Hanya berikan JSON yang valid, tanpa teks lain.
    """

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {
                    "role": "system", 
                    "content": "Anda adalah ahli gizi bersertifikat Indonesia yang memahami regulasi BPOM dan standar gizi Indonesia. Berikan respons hanya dalam format JSON yang valid, tanpa formatting markdown."
                },
                {"role": "user", "content": prompt}
            ],
            max_tokens=1200,
            temperature=0.7
        )
        
        ai_response = response.choices[0].message.content.strip()
        
        nutrition_data = clean_json_response(ai_response)
        
        if nutrition_data:
            return {
                'analysis': nutrition_data,
                'insights': generate_insights_text_indonesian(nutrition_data),
                'success': True
            }
        else:
            return {
                'analysis': {'raw_response': ai_response},
                'insights': ai_response,
                'success': True
            }
            
    except Exception as e:
        return {
            'analysis': {},
            'insights': f"Analisis AI gagal: {str(e)}",
            'success': False
        }

def generate_insights_text_indonesian(nutrition_data):
    """
    Menghasilkan insight yang mudah dibaca dalam bahasa Indonesia
    """
    insights = []
    
    if 'jenis_produk' in nutrition_data:
        insights.append(f"📦 **Jenis Produk**: {nutrition_data['jenis_produk']}")
    
    if 'rating_kesehatan' in nutrition_data:
        rating = nutrition_data['rating_kesehatan']
        if isinstance(rating, str) and '/' in rating:
            num_rating = rating.split('/')[0]
        else:
            num_rating = str(rating)
        
        try:
            rating_num = int(num_rating)
            if rating_num >= 8:
                rating_desc = "Sangat Baik"
            elif rating_num >= 6:
                rating_desc = "Baik"
            elif rating_num >= 4:
                rating_desc = "Cukup"
            else:
                rating_desc = "Kurang Baik"
        except:
            rating_desc = ""
            
        insights.append(f"⭐ **Rating Kesehatan**: {rating}/10 ({rating_desc})")
    
    target_info = []
    if 'konsumen_target' in nutrition_data:
        target_info.append(nutrition_data['konsumen_target'])
    if 'kesesuaian_usia' in nutrition_data:
        target_info.append(f"Usia: {nutrition_data['kesesuaian_usia']}")
    
    if target_info:
        insights.append(f"👥 **Target Konsumen**: {' | '.join(target_info)}")
    
    if 'bahan_utama' in nutrition_data:
        bahan = nutrition_data['bahan_utama']
        if isinstance(bahan, list):
            insights.append(f"🧪 **Bahan Utama**: {', '.join(bahan)}")
        else:
            insights.append(f"🧪 **Bahan Utama**: {bahan}")
    
    if 'manfaat_gizi' in nutrition_data:
        manfaat = nutrition_data['manfaat_gizi']
        if isinstance(manfaat, list):
            manfaat_text = '\n   • ' + '\n   • '.join(manfaat)
            insights.append(f"✅ **Manfaat Gizi**:{manfaat_text}")
        else:
            insights.append(f"✅ **Manfaat Gizi**: {manfaat}")
    
    if 'perhatian' in nutrition_data:
        perhatian = nutrition_data['perhatian']
        if isinstance(perhatian, list) and perhatian:
            perhatian_text = '\n   • ' + '\n   • '.join(perhatian)
            insights.append(f"⚠️ **Perhatian**:{perhatian_text}")
        elif perhatian:
            insights.append(f"⚠️ **Perhatian**: {perhatian}")
    
    if 'peringatan_alergen' in nutrition_data:
        alergen = nutrition_data['peringatan_alergen']
        if isinstance(alergen, list) and alergen:
            alergen_text = ', '.join(alergen)
            insights.append(f"🚨 **Peringatan Alergen**: {alergen_text}")
        elif alergen:
            insights.append(f"🚨 **Peringatan Alergen**: {alergen}")
    
    if 'cara_konsumsi' in nutrition_data:
        insights.append(f"🍽️ **Cara Konsumsi**: {nutrition_data['cara_konsumsi']}")
    
    if 'rekomendasi' in nutrition_data:
        insights.append(f"💡 **Rekomendasi**: {nutrition_data['rekomendasi']}")
    
    return "\n\n".join(insights) if insights else "Analisis berhasil diselesaikan."

def analisis_indonesia_cadangan(extracted_text):
    """
    Analisis cadangan yang disesuaikan untuk produk Indonesia
    """
    if any(word in extracted_text.lower() for word in ['susu', 'bubuk whey', 'laktosa']):
        jenis = "Susu Formula/Bubuk"
        target = "Anak-anak dan remaja"
        usia = "12 bulan ke atas"
    elif any(word in extracted_text.lower() for word in ['mie', 'tepung terigu', 'bumbu']):
        jenis = "Makanan Instan"
        target = "Remaja dan dewasa"
        usia = "3 tahun ke atas"
    else:
        jenis = "Produk Makanan Olahan"
        target = "Anak-anak dan dewasa"
        usia = "3 tahun ke atas"
    
    analisis = {
        "jenis_produk": jenis,
        "rating_kesehatan": "6/10",
        "bahan_utama": ["Susu bubuk", "DHA", "Probiotik", "Vitamin dan mineral"],
        "manfaat_gizi": [
            "Mengandung kalsium untuk pertumbuhan tulang",
            "DHA untuk perkembangan otak",
            "Probiotik untuk kesehatan pencernaan",
            "Diperkaya vitamin dan mineral"
        ],
        "perhatian": [
            "Mengandung madu (tidak untuk bayi di bawah 12 bulan)",
            "Mengandung lesitin kedelai (potensi alergen)",
            "Perisa buatan"
        ],
        "konsumen_target": target,
        "rekomendasi": "Cocok untuk anak yang memerlukan nutrisi tambahan. Hindari jika alergi susu atau kedelai. Konsultasi dokter untuk bayi.",
        "peringatan_alergen": ["Susu", "Kedelai", "Ikan (sumber DHA)"],
        "kesesuaian_usia": usia,
        "cara_konsumsi": "Larutkan dengan air hangat sesuai petunjuk kemasan. Konsumsi 1-2 gelas per hari."
    }
    
    return {
        'analysis': analisis,
        'insights': generate_insights_text_indonesian(analisis),
        'success': True
    }

def analyze_food_for_diabetes(extracted_text, user_profile=None):
    """
    Analyze food specifically for diabetes management
    """
    user_context = ""
    if user_profile:
        user_context = f"""
        Konteks Pengguna:
        - Usia: {user_profile.usia} tahun
        - Berat badan: {user_profile.berat_badan or 'Tidak diketahui'} kg
        - Tinggi badan: {user_profile.tinggi_badan or 'Tidak diketahui'} cm
        - BMI: {user_profile.bmi or 'Tidak diketahui'}
        - Kadar gula terakhir: {user_profile.kadar_gula_terakhir or 'Tidak diketahui'} mg/dL
        - Status: {user_profile.status_gula_darah}
        - Riwayat penyakit: {user_profile.riwayat_penyakit or 'Tidak ada'}
        """
    
    prompt = f"""
    Anda adalah dokter endokrinologi dan ahli gizi yang mengkhususkan diri dalam manajemen diabetes.
    Analisis produk makanan berikut untuk penderita diabetes.
    
    {user_context}
    
    Komposisi produk: {extracted_text}
    
    Berikan analisis dalam format JSON:
    {{
        "nama_produk": "Nama/jenis produk",
        "diabetes_friendly": true/false,
        "indeks_glikemik_estimasi": "Rendah/Sedang/Tinggi",
        "rekomendasi_konsumsi": "Aman/Hati-hati/Hindari",
        "porsi_aman": "Saran porsi untuk penderita diabetes",
        "kandungan_gula": "Analisis kandungan gula",
        "serat_analysis": "Analisis kandungan serat",
        "dampak_gula_darah": "Prediksi dampak terhadap gula darah",
        "alternatif_sehat": ["Saran produk alternatif yang lebih sehat"],
        "tips_konsumsi": ["Tips cara mengonsumsi yang aman"],
        "peringatan": ["Peringatan khusus untuk diabetesi"],
        "skor_diabetes": "1-10 (10 = sangat aman untuk diabetes)"
    }}
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Anda adalah dokter spesialis diabetes yang memberikan saran medis berdasarkan evidance-based medicine."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1200,
            temperature=0.7
        )
        
        ai_response = response.choices[0].message.content.strip()
        
        cleaned = re.sub(r'```json\s*', '', ai_response)
        cleaned = re.sub(r'```\s*$', '', cleaned)
        
        try:
            return json.loads(cleaned.strip())
        except json.JSONDecodeError:
            return {"raw_response": ai_response}
            
    except Exception as e:
        return {"error": f"Analisis AI gagal: {str(e)}"}

def generate_diabetes_recipe(budget, available_ingredients, dietary_preferences, user_profile=None):
    """
    Generate diabetes-friendly recipe based on budget and ingredients
    """
    user_context = ""
    if user_profile:
        user_context = f"Usia: {user_profile.usia}, BMI: {user_profile.bmi or 'Tidak diketahui'}, Status gula: {user_profile.status_gula_darah}"
    
    prompt = f"""
    Sebagai chef dan nutritionist khusus diabetes, buatkan resep yang:
    - Budget: Rp {budget}
    - Bahan tersedia: {', '.join(available_ingredients)}
    - Preferensi: {dietary_preferences}
    - Konteks pengguna: {user_context}
    
    Format JSON:
    {{
        "nama_resep": "Nama resep",
        "deskripsi": "Deskripsi singkat",
        "bahan_bahan": ["bahan1: jumlah", "bahan2: jumlah"],
        "langkah_langkah": ["langkah 1", "langkah 2"],
        "estimasi_budget": harga_total,
        "informasi_gizi": {{
            "kalori_per_porsi": angka,
            "karbohidrat": "X gram",
            "protein": "X gram", 
            "serat": "X gram"
        }},
        "indeks_glikemik": "Rendah/Sedang",
        "waktu_memasak": angka_menit,
        "porsi": angka,
        "tips_diabetes": ["tips khusus diabetesi"],
        "manfaat_kesehatan": ["manfaat untuk kontrol gula darah"]
    }}
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Anda adalah chef nutritionist yang ahli dalam masakan untuk diabetesi."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1500,
            temperature=0.8
        )
        
        ai_response = response.choices[0].message.content.strip()
        
        cleaned = re.sub(r'```json\s*', '', ai_response)
        cleaned = re.sub(r'```\s*$', '', cleaned)
        
        try:
            return json.loads(cleaned.strip())
        except json.JSONDecodeError:
            return {"raw_response": ai_response}
            
    except Exception as e:
        return {"error": f"Pembuatan resep gagal: {str(e)}"}

def diabetes_chatbot_response(user_message, user_profile=None, conversation_history=[]):
    """
    Diabetes expert chatbot
    """
    user_context = ""
    if user_profile:
        user_context = f"""
        Data Pasien:
        - Nama: {user_profile.nama_lengkap}
        - Usia: {user_profile.usia} tahun
        - BMI: {user_profile.bmi or 'Tidak diketahui'}
        - Kadar gula terakhir: {user_profile.kadar_gula_terakhir or 'Tidak diketahui'} mg/dL
        - Status: {user_profile.status_gula_darah}
        - Riwayat penyakit: {user_profile.riwayat_penyakit or 'Tidak ada'}
        """
    
    context = "\n".join([f"{msg['role']}: {msg['content']}" for msg in conversation_history[-5:]])  # Last 5 messages
    
    prompt = f"""
    Anda adalah Dr. DiabetCare, dokter spesialis endokrinologi yang ramah dan berpengalaman 20 tahun menangani diabetes.
    
    {user_context}
    
    Riwayat percakapan:
    {context}
    
    Pertanyaan pasien: {user_message}
    
    Berikan jawaban yang:
    1. Medis akurat berdasarkan guidelines terkini
    2. Mudah dipahami pasien
    3. Empati dan supportif
    4. Sertakan saran praktis
    5. Jika perlu, sarankan konsultasi langsung ke dokter
    
    Hindari:
    - Diagnosis pasti tanpa pemeriksaan
    - Rekomendasi obat spesifik
    - Menggantikan konsultasi medis langsung
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Anda adalah Dr. DiabetCare, dokter spesialis endokrinologi yang berpengalaman dan empatis."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=800,
            temperature=0.7
        )
        
        return response.choices[0].message.content.strip()
        
    except Exception as e:
        return f"Maaf, saat ini saya mengalami gangguan teknis. Silakan coba lagi atau konsultasi langsung ke dokter jika urgent. Error: {str(e)}"