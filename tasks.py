from robocorp.tasks import task
from robocorp import browser
from RPA.HTTP import HTTP
from RPA.Excel.Files import Files
from RPA.Tables import Tables
from RPA.PDF import PDF
from RPA.Archive import Archive

@task
def order_robots_from_RobotSpareBin():
    browser.configure(slowmo=100)
    open_robot_order_website()
    download_csv_file()
    get_orders()

def open_robot_order_website():
    browser.goto("https://robotsparebinindustries.com/#/robot-order")

def download_csv_file():
    http = HTTP()
    http.download(url="https://robotsparebinindustries.com/orders.csv", overwrite=True)

def close_annoying_modal():
    page = browser.page()
    page.click("text=OK")

def get_orders():
    "Read data from excel"
    csv_file = Tables()
    worksheet = csv_file.read_table_from_csv("orders.csv")
    for row in worksheet:
        fill_the_form(row)

def fill_the_form(order):
    page = browser.page()
    close_annoying_modal()
    robot_type = {
        "1" : "Roll-a-thor",
        "2" : "Peanut crusher",
        "3" : "D.A.V.E",
        "4" : "Andy Roid",
        "5" : "Spanner mate",
        "6" : "Drillbit 2000"
    }
    head_number = order["Head"]
    page.select_option("#head",robot_type.get(head_number) + " head")
    body_number = robot_type.get(order["Body"]) + " body"
    page.click("label:text('{}')".format(body_number))
    page.fill("input[placeholder='Enter the part number for the legs']", order["Legs"])
    page.fill("#address", order["Address"])
    page.click("#order")
    bl_error = error_exists()
    while bl_error:
        page.click("#order")
        bl_error = error_exists()
    order_another = page.query_selector("#order-another")
    if order_another:
        store_receipt_as_pdf(order["Order number"])
        screenshot_robot(order["Order number"])
        order_another_robot()

def error_exists():
    page = browser.page()
    return page.locator(".alert.alert-danger").is_visible()

def store_receipt_as_pdf(order_number):
    output_dir = "output/Receipts/"
    file_name = "Receipt_Order" + order_number + ".pdf"
    page = browser.page()
    receipt_html = page.locator("#receipt").inner_html()
    pdf = PDF()
    pdf.html_to_pdf(receipt_html, output_dir + file_name)

def screenshot_robot(order_number):
    page = browser.page()
    page.locator("#robot-preview-image").screenshot(path="output/robot_order_" + order_number + ".png")
    embed_screenshot_to_receipt("output/robot_order_" + order_number + ".png", "output/Receipts/Receipt_Order" + order_number + ".pdf")

def embed_screenshot_to_receipt(screenshot, pdf_file):
    pdf = PDF()
    pdf.open_pdf(pdf_file)
    pdf.add_watermark_image_to_pdf(screenshot, pdf_file)

def order_another_robot():
    page = browser.page()
    page.click("#order-another")

def archive_receipts():
    """Archives all the receipt pdfs into a single zip archive"""
    lib = Archive()
    lib.archive_folder_with_zip("./output/receipts", "./output/receipts.zip")