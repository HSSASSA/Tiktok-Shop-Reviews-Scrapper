import json
from playwright.sync_api import sync_playwright, Page

# Function to search for products by keyword and extract their titles and links
def get_products_by_keyword(keyword: str, page: Page):
    page.goto("https://www.tiktok.com/shop/s/", timeout=50000)
    page.fill("input[aria-label='Search']", keyword)
    page.keyboard.press("Enter")

    print(page.locator("//*[@id='root']/div/div/div/div[2]/div/div[2]/div[1]/h2").text_content())
    # Click 'View more' button if it exists
    view_more_btn = page.locator('xpath=//*[@id="root"]/div/div/div/div[2]/div/div[2]/div[2]/div[2]/button')
    
    page.wait_for_selector('//*[@id="root"]/div/div/div/div[2]/div/div[2]', timeout=50000)
    if view_more_btn.count() > 0 and view_more_btn.first.is_visible():
        view_more_btn.first.click()
        print("Clicked 'View more' button.")
        # Wait for more products to load (wait for the number of product divs to increase)
        parent_xpath = '//*[@id="root"]/div/div/div/div[2]/div/div[2]/div[2]/div[1]'
        initial_count = page.locator(f"{parent_xpath}/div").count()
        page.wait_for_function(
            f"document.evaluate('{parent_xpath}/div', document, null, XPathResult.ORDERED_NODE_SNAPSHOT_TYPE, null).snapshotLength > {initial_count}",
            timeout=15000
        )
    else:
        print("No 'View more' button found.")
        parent_xpath = '//*[@id="root"]/div/div/div/div[2]/div/div[2]/div[2]/div[1]'

    page.wait_for_selector(f"{parent_xpath}/div")
    child_divs = page.locator(f"{parent_xpath}/div")
    print(f"Number of products found : {child_divs.count()}")

    all_data = []
    for i in range(child_divs.count()):
        child = child_divs.nth(i)
        link = child.locator("xpath=.//div/div[2]/div[1]/a").get_attribute("href")
        title = child.locator("xpath=.//div/div[2]/div[1]/a/h3").text_content()
        all_data.append({"Product": title, "Link": link})
    return all_data

# Function to get reviews for a specific product given its link
def get_reviews_by_product(product_link: str, page: Page):
    page.goto(product_link, timeout=50000)

    reviews_xpath = '//*[@id="root"]/div/div/div/div[2]/div/div[2]/div[1]/div[2]/div[2]'
    view_more_btn = page.locator(f"{reviews_xpath}//span[normalize-space(.)='View more']")

    page.wait_for_selector('//*[@id="root"]/div/div/div/div[2]/div/div[2]', timeout=50000)

    if view_more_btn.count() > 0 and view_more_btn.first.is_visible():
        view_more_btn.first.click()
        print("Clicked 'View more'")
    else:
        print("No 'View more' button for this product")
        
    child_divs = page.locator(f"{reviews_xpath}/div[@class='flex flex-col mb-20']") # where the reviews are located

    if child_divs.count() == 0:
        print("No reviews found")
        return []

    all_reviews = []
    print(f"Number of reviews: {child_divs.count()}")
    for i in range(child_divs.count()):
        child = child_divs.nth(i)
        username = child.locator("xpath=.//div[@class='flex flex-row items-center']/div/span").text_content()
        rating_Rating = child.locator("xpath=.//div[@role='img']").get_attribute("aria-label")
        rating = rating_Rating[7:] if rating_Rating else None # to Eliminate "Rating: " prefix
        comment = child.locator("xpath=.//span[contains(@class,'H4-Regular')]").text_content()
        item_Item = child.locator("xpath=.//span[contains(text(),'Item:')]").text_content()
        item = item_Item[6:] if item_Item else None # to Eliminate "Item: " prefix
        date = child.locator("xpath=.//span[contains(@class,'Headline-Regular') and not(contains(text(),'Item:'))]").text_content()
        all_reviews.append({
            "Username": username,
            "Rating": rating,
            "Comment": comment,
            "Item": item,
            "Date": date,
        })
    return all_reviews


with sync_playwright() as p:
    browser = p.chromium.launch(
        # proxy={"server": "X.X.X.X:X"}, # Uncomment and set your proxy if needed 
        headless=False
    )
    page = browser.new_page()

    products = get_products_by_keyword("lancome", page)

    for product in products:
        product["Reviews"] = get_reviews_by_product(product["Link"], page)

    with open('products_with_reviews.json', 'w', encoding='utf-8') as f:
        json.dump(products, f, ensure_ascii=False, indent=4)
    browser.close()
    
    print("Data saved to products_with_reviews.json")