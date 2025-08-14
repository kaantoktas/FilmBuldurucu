import requests
import json

TMDB_API_KEY = "d3920c01effff96b0e23d4249545b226"
BASE_URL = "https://api.themoviedb.org/3"

def film_ara(film_adi):
    """
    Kullanıcının girdiği film adına göre TMDB'de filmleri arar.
    Bulunan filmlerin listesini (ID, Başlık, Yıl) döndürür.
    """
    search_url = f"{BASE_URL}/search/movie"
    params = {
        "api_key": TMDB_API_KEY,
        "query": film_adi,
        "language": "tr-TR" 
    }
    try:
        response = requests.get(search_url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        filmler = []
        for result in data.get("results", []):
            film_id = result.get("id")
            baslik = result.get("title")
            cik_tarihi = result.get("release_date", "")
            yil = cik_tarihi.split("-")[0] if cik_tarihi else "Bilinmiyor"
            
            filmler.append({"id": film_id, "baslik": baslik, "yil": yil})
        return filmler
    except requests.exceptions.RequestException as e:
        print(f"Hata: Film arama sırasında bağlantı sorunu: {e}")
        return []

def film_detaylari_getir(film_id):
    """
    Verilen film ID'sine göre filmin detaylarını (türler, özet vb.) çeker.
    """
    details_url = f"{BASE_URL}/movie/{film_id}"
    params = {
        "api_key": TMDB_API_KEY,
        "language": "tr-TR"
    }
    try:
        response = requests.get(details_url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        turler = [genre["name"] for genre in data.get("genres", [])]
        return {"turler": turler, "ozet": data.get("overview", "Özet yok.")}
    except requests.exceptions.RequestException as e:
        print(f"Hata: Film detayları çekilirken bağlantı sorunu: {e}")
        return None

def tur_bazli_film_oner(tercih_turleri, haric_tut_film_idleri, limit=5):
    """
    Belirli türlere sahip filmleri önerir.
    """
    onerilen_filmler = []
    page = 1
    
    
    while len(onerilen_filmler) < limit and page <= 5: 
        discover_url = f"{BASE_URL}/discover/movie"
        params = {
            "api_key": TMDB_API_KEY,
            "with_genres": ",".join([str(id_map.get(tur, "")) for tur in tercih_turleri if id_map.get(tur)]),
            "sort_by": "popularity.desc", # Popülerliğe göre sırala
            "language": "tr-TR",
            "page": page
        }
        
        try:
            response = requests.get(discover_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            for result in data.get("results", []):
                if result.get("id") not in haric_tut_film_idleri:
                    onerilen_filmler.append(result.get("title"))
                    if len(onerilen_filmler) >= limit:
                        break
            page += 1
        except requests.exceptions.RequestException as e:
            print(f"Hata: Film önerileri çekilirken bağlantı sorunu: {e}")
            break
            
    return onerilen_filmler[:limit] # Limiti aşmamak için kes


id_map = {
    "Aksiyon": 28, "Macera": 12, "Animasyon": 16, "Komedi": 35, "Suç": 80,
    "Belgesel": 99, "Dram": 18, "Aile": 10751, "Fantastik": 14, "Tarih": 36,
    "Korku": 27, "Müzik": 10402, "Gizem": 9648, "Romantik": 10749, "Bilim Kurgu": 878,
    "TV Filmi": 10770, "Gerilim": 53, "Savaş": 10752, "Western": 37
}

# --- Ana Program Akışı ---
if __name__ == "__main__":
    print("🎬 Film Önericiye Hoş Geldiniz! 🎬")
    
    while True:
        film_adi_girisi = input("\nSevdiğiniz bir film adını girin (Örn: Matrix, Inception) veya çıkmak için 'q': ").strip()
        
        if film_adi_girisi.lower() == 'q':
            print("Uygulamadan çıkılıyor. İyi seyirler!")
            break
        
        bulunan_filmler = film_ara(film_adi_girisi)
        
        if not bulunan_filmler:
            print("Üzgünüz, aradığınız film bulunamadı. Lütfen başka bir film deneyin.")
            continue
            
        print("\nBulunan filmler:")
        for i, film in enumerate(bulunan_filmler[:5]): # İlk 5 filmi göster
            print(f"{i+1}. {film['baslik']} ({film['yil']})")

        secim = input("Hangi filmi seçiyorsunuz? (Sıra numarasını girin): ").strip()
        try:
            secim_index = int(secim) - 1
            if 0 <= secim_index < len(bulunan_filmler[:5]):
                secilen_film_id = bulunan_filmler[secim_index]["id"]
                secilen_film_baslik = bulunan_filmler[secim_index]["baslik"]

                film_detay = film_detaylari_getir(secilen_film_id)
                
                if film_detay:
                    tercih_turleri = film_detay["turler"]
                    print(f"\n'{secilen_film_baslik}' filminin türleri: {', '.join(tercih_turleri)}")
                    print(f"Özet: {film_detay['ozet']}")

                    print(f"\n'{secilen_film_baslik}' filmine benzer öneriler:")
                    oneriler = tur_bazli_film_oner(tercih_turleri, [secilen_film_id])
                    
                    if oneriler:
                        for onerilen in oneriler:
                            print(f"- {onerilen}")
                    else:
                        print("Bu türlerde başka film önerisi bulunamadı.")
                else:
                    print("Seçilen filmin detayları alınamadı.")
            else:
                print("Geçersiz seçim. Lütfen listedeki bir numara girin.")
        except ValueError:
            print("Geçersiz giriş. Lütfen bir sayı girin.")
        except Exception as e:
            print(f"Bir hata oluştu: {e}")