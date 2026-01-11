import requests
from bs4 import BeautifulSoup
import firebase_admin
from firebase_admin import credentials, db
import time
from datetime import datetime

# Firebase ချိတ်ဆက်မှု
# မှတ်ချက် - serviceAccountKey.json ဖိုင်သည် ဤဖိုင်နှင့် folder တစ်ခုတည်းမှာ ရှိရပါမည်
cred = credentials.Certificate("serviceAccountKey.json")
firebase_admin.initialize_app(cred, {
    'databaseURL': 'https://billionthai-2d3d-default-rtdb.asia-southeast1.firebasedatabase.app/'
})

def scrape_data():
    try:
        url = "https://www.set.or.th/en/market/index"
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.text, 'html.parser')

        # ဝဘ်ဆိုဒ်မှ SET နှင့် Value ကို ရှာဖွေခြင်း
        # (မှတ်ချက်- ဝဘ်ဆိုဒ် tag များပြောင်းလဲပါက ဤနေရာတွင် ပြန်ညှိရန်လိုအပ်သည်)
        indices = soup.find_all("div", class_="table-index")
        set_val = indices[0].find("td").text.strip()
        value_val = indices[1].find("td").text.strip()
        
        # 2D တွက်နည်း (SET နောက်ဆုံးဂဏန်း + Value ရှေ့ဂဏန်း)
        live_2d = set_val[-1] + value_val[-2]
        
        current_time = datetime.now().strftime("%d %b, %I:%M %p")

        # Firebase Database သို့ ပို့ဆောင်ခြင်း
        ref = db.reference('Live_Data')
        ref.update({
            'live_2d': live_2d,
            'update_time': current_time,
            '1201_set': set_val,
            '1201_value': value_val,
            '430_set': set_val,
            '430_value': value_val,
            # Modern နှင့် Internet အတွက် 9:30 AM / 2:00 PM logic များ ဤတွင် ထည့်နိုင်သည်
        })
        print(f"Updated: {live_2d} at {current_time}")

    except Exception as e:
        print(f"Error scraping: {e}")

if __name__ == "__main__":
    while True:
        scrape_data()
        time.sleep(60) # ၁ မိနစ်လျှင် တစ်ကြိမ် Update လုပ်မည်