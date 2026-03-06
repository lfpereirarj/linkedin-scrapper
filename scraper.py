import gspread
from playwright.sync_api import sync_playwright
import time
import random

def setup_sheets(sheet_name):
    # Lembre-se que o arquivo deve se chamar 'credentials.json' ou você deve mudar o nome aqui
    gc = gspread.service_account(filename='credentials.json')
    sh = gc.open(sheet_name).sheet1

    if not sh.get_all_values():
        sh.append_row(["Título", "Empresa", "Localização", "Link"])
    return sh

def scrape_linkedin_jobs(search_query):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)

        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        url = f"https://br.linkedin.com/jobs/search/?keywords={search_query}&location=Brasil&geoId=106057199"
        page.goto(url)

        try:
            page.wait_for_selector("button[aria-label='Fechar']", timeout=5000)
            page.click("button[aria-label='Fechar']")
            print("Modal de login fechado com sucesso.")
        except:
            print("Modal de login não apareceu ou já estava fechado.")

        try:
            page.wait_for_selector(".job-search-card", timeout=10000)
        except:

            page.screenshot(path="erro_carregamento.png")
            print("Erro: As vagas não carregaram. Verifique 'erro_carregamento.png'")
            browser.close()
            return []

        jobs = []
        cards = page.query_selector_all(".job-search-card")

        for card in cards[:10]:
            try:
                title = card.query_selector(".base-search-card__title").inner_text().strip()
                company = card.query_selector(".base-search-card__subtitle").inner_text().strip()
                location_val = card.query_selector(".job-search-card__location").inner_text().strip()
                link = card.query_selector("a").get_attribute("href").split('?')[0] # Limpa o link
                
                jobs.append([title, company, location_val, link])
                
            except Exception as e:
                print(f"Erro ao extrair detalhes: {e}")
                continue
        
        browser.close()
        return jobs

if __name__ == "__main__":
    SHEET_NAME = "Minha Planilha de Vagas - LinkedIn"

    print("Acedendo ao Google Sheets...")
    sheet = setup_sheets(SHEET_NAME)

    print("Iniciando a raspagem no LinkedIn...")
    jobs_list = scrape_linkedin_jobs("Frontend")

    if jobs_list:
        print(f"Encontradas {len(jobs_list)} vagas. Salvando no Google Sheets...")
        sheet.append_rows(jobs_list)
        print("Vagas salvas com sucesso!")
    else:
        print("Nenhuma vaga encontrada.")