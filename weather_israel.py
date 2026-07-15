# import asyncio
# from mcp.server.fastmcp import FastMCP
# from playwright.async_api import async_playwright

# mcp = FastMCP("WeatherIsrael")

# browser_manager = {"browser": None, "page": None, "playwright": None}

# async def get_page():
#     if not browser_manager["browser"]:
#         browser_manager["playwright"] = await async_playwright().start()
#         browser_manager["browser"] = await browser_manager["playwright"].chromium.launch(headless=False)
#         browser_manager["page"] = await browser_manager["browser"].new_page()
#     return browser_manager["page"]

# # @mcp.tool()
# # async def get_israel_weather_report(city_name: str):
# #     """
# #     כלי משולב: פותח את אתר מזג האוויר, מחפש את העיר ומחזיר את נתוני התחזית המפורטים.
# #     """
# #     page = await get_page()
    
# #     try:
# #         # 1. ניווט וטעינה
# #         await page.goto("https://www.weather2day.co.il/forecast", wait_until="networkidle")
        
# #         # 2. חיפוש העיר (לפי ה-ID שנתת)
# #         search_input = "#city_search_forecast"
# #         await page.wait_for_selector(search_input, state="visible")
# #         await page.fill(search_input, "")
# #         await page.type(search_input, city_name, delay=100)
        
# #         # 3. בחירה מהרשימה
# #         list_id = "#city_search_forecastautocomplete-list"
# #         await page.wait_for_selector(list_id, state="visible", timeout=5000)
# #         await page.click(f"{list_id} div")
        
# #         # 4. המתנה קריטית לטעינת נתוני התחזית בדף החדש
# #         # אנחנו מחכים לאלמנט שמכיל את הטמפרטורה
# #         await page.wait_for_selector(".temp-wrap, .forecast-wrap", timeout=10000)
        
# #         # 5. חילוץ המידע באמצעות evaluate (רץ בתוך הדפדפן)
# #         weather_info = await page.evaluate('''() => {
# #             const getTxt = (sel) => document.querySelector(sel)?.innerText?.strip() || "";
            
# #             const city = getTxt('h1'); // שם העיר בדף
# #             const temp = getTxt('.current-temp'); 
# #             const desc = getTxt('.weather-desc');
# #             const feelsLike = getTxt('.feels-like');
# #             const humidity = getTxt('.humidity');
# #             const forecast = getTxt('.forecast-text');
            
# #             return `תחזית עבור: ${city}\nטמפרטורה: ${temp}\nתיאור: ${desc}\nמרגיש כמו: ${feelsLike}\nלחות: ${humidity}\nפירוט: ${forecast}`;
# #         }''')
        
# #         return weather_info if len(weather_info) > 50 else "הדף נטען אך המידע לא חולץ כראוי. נסה שוב."

# #     except Exception as e:
# #         return f"שגיאה בתהליך: {str(e)}"





# @mcp.tool()
# async def get_israel_weather_report(city_name: str):
#     """
#     מחלץ נתוני מזג אוויר מהדף תוך התמקדות ב-Class המרכזי שנמצא.
#     """
#     page = await get_page()
    
#     try:
#         # 1. ניווט וחיפוש (כמו קודם)
#         await page.goto("https://www.weather2day.co.il/forecast", wait_until="networkidle")
#         search_input = "#city_search_forecast"
#         await page.wait_for_selector(search_input, state="visible")
#         await page.fill(search_input, city_name)
        
#         # 2. בחירה מהרשימה
#         list_id = "#city_search_forecastautocomplete-list"
#         await page.wait_for_selector(list_id, state="visible", timeout=5000)
#         await page.click(f"{list_id} div")
        
#         # 3. המתנה ל-Class שזיהית
#         await page.wait_for_selector(".current-weather", timeout=10000)
        
#         # 4. חילוץ חכם מתוך ה-DIV המרכזי
#         weather_info = await page.evaluate('''() => {
#             const container = document.querySelector('.current-weather');
#             if (!container) return "האלמנט current-weather לא נמצא בדף";
            
#             // שליפת כל הטקסט מהקונטיינר וניקוי רווחים
#             const fullText = container.innerText.replace(/\\n+/g, '\\n').trim();
            
#             // ניסיון לשלוף את הכותרת (שם העיר)
#             const cityTitle = document.querySelector('h1')?.innerText || "";
            
#             return `עיר: ${cityTitle}\\nנתונים מתוך current-weather:\\n${fullText}`;
#         }''')
        
#         return weather_info

#     except Exception as e:
#         return f"שגיאה בתהליך החילוץ: {str(e)}"






# if __name__ == "__main__":
#     mcp.run()



import asyncio
from mcp.server.fastmcp import FastMCP
from playwright.async_api import async_playwright

mcp = FastMCP("WeatherIsrael")

browser_manager = {"browser": None, "page": None, "playwright": None}

async def get_page():
    if not browser_manager["browser"]:
        browser_manager["playwright"] = await async_playwright().start()
        # headless=False מאפשר לך לראות את הדפדפן עובד. בייצור כדאי לשנות ל-True.
        browser_manager["browser"] = await browser_manager["playwright"].chromium.launch(headless=False)
        browser_manager["page"] = await browser_manager["browser"].new_page()
    return browser_manager["page"]

@mcp.tool()
async def get_israel_weather_report(city_name: str):
    """
    מחלץ נתוני מזג אוויר נוכחיים ותחזית מפורטת לימים הקרובים (כולל יום רביעי ושאר השבוע).
    """
    page = await get_page()
    
    try:
        # 1. ניווט וחיפוש העיר
        await page.goto("https://www.weather2day.co.il/forecast", wait_until="networkidle")
        search_input = "#city_search_forecast"
        await page.wait_for_selector(search_input, state="visible")
        await page.fill(search_input, city_name)
        
        # 2. בחירה מהרשימה האוטומטית
        list_id = "#city_search_forecastautocomplete-list"
        await page.wait_for_selector(list_id, state="visible", timeout=5000)
        await page.click(f"{list_id} div")
        
        # 3. המתנה לטעינת נתוני התחזית (הנוכחי והשבועי)
        await page.wait_for_selector(".current-weather", timeout=10000)
        await page.wait_for_selector(".hourly_forecast_container", timeout=10000)
        
        # 4. חילוץ מובנה של כל המידע מהדף
        weather_info = await page.evaluate('''() => {
            const results = {
                city: document.querySelector('h1')?.innerText || "עיר לא ידועה",
                current: document.querySelector('.current-weather')?.innerText.trim() || "",
                forecast_days: []
            };

            // מעבר על כל יום בנפרד בתוך הקונטיינר של התחזית
            const days = document.querySelectorAll('.hourly_forecast_container details');
            days.forEach(day => {
                const dayName = day.querySelector('.hourly_day')?.innerText.trim() || "";
                // חילוץ נתוני הטבלה (שעות, טמפרטורות, תיאור) עבור אותו יום
                const dayTable = day.querySelector('table')?.innerText.replace(/\\t+/g, ' ').trim() || "";
                
                if (dayName) {
                    results.forecast_days.push(`--- ${dayName} ---\\n${dayTable}`);
                }
            });

            return results;
        }''')
        
        # 5. עיבוד הפלט לפורמט טקסטואלי שה-LLM יבין בקלות
        final_output = f"מזג אוויר עבור: {weather_info['city']}\\n\\n"
        final_output += f"מצב נוכחי:\\n{weather_info['current']}\\n\\n"
        final_output += "תחזית לימים הקרובים:\\n"
        
        if weather_info['forecast_days'].length > 0:
            final_output += weather_info['forecast_days'].join('\\n\\n');
        else:
            final_output += "לא נמצא פירוט לימים הקרובים.";

        return final_output

    except Exception as e:
        return f"שגיאה בתהליך החילוץ: {str(e)}"

if __name__ == "__main__":
    mcp.run()