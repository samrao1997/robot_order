from this import d
from robocorp.tasks import task
from robocorp import browser

from RPA.HTTP import HTTP
from RPA.Tables import Tables
from RPA.PDF import PDF
from RPA.Archive import Archive

@task
def order_robots_from_RobotSpareBin():
    """
    Orders robots from RobotSpareBin Industries Inc.
    Saves the order HTML receipt as a PDF file.
    Saves the screenshot of the ordered robot.
    Embeds the screenshot of the robot to the PDF receipt.
    Creates ZIP archive of the receipts and the images.
    """
    browser.configure(slowmo=100)
    
    open_robot_order_website()
    orders = get_orders()

    for order in orders:
        close_annoying_modal()
        fill_the_form(order)
        preview_the_robot()
        order_the_robot()
        pdf_path = save_receipt_as_pdf(order["Order number"])
        screenshot_path = screenshot_the_robot(order["Order number"])
        embed_screenshot_to_receipt(screenshot_path, pdf_path)
        go_to_next_order()
    archive_receipts()

def close_annoying_modal():
    page = browser.page()
    page.click("button:text('OK')")

def open_robot_order_website():
    browser.goto("https://robotsparebinindustries.com/#/robot-order")


def get_orders():
    http = HTTP()
    http.download(url="https://robotsparebinindustries.com/orders.csv", overwrite=True)
    tables = Tables()
    return tables.read_table_from_csv(path="orders.csv", columns=["Order number", "Head", "Body", "Legs", "Address"])

def fill_the_form(order):
    page = browser.page()
    page.select_option("#head", order["Head"])
    page.click(f"#id-body-{order['Body']}")
    page.get_by_placeholder("Enter the part number for the legs").fill(str(order["Legs"]))
    page.fill("#address", order["Address"])

def preview_the_robot():
    page = browser.page()
    page.click("button:text('Preview')")

def order_the_robot():
    page = browser.page()
    page.click("button:text('Order')")

    if not page.get_by_text("Order another robot").is_visible():
        order_the_robot()

def save_receipt_as_pdf(order_number):
    page = browser.page()
    order_receipt_html = page.locator("#receipt").inner_html()
    pdf = PDF()
    pdf_path = "output/receipts/{0}.pdf".format(order_number)
    pdf.html_to_pdf(order_receipt_html, pdf_path)
    return pdf_path

def screenshot_the_robot(order_number):
    page = browser.page()
    screenshot_path = "output/screenshots/{0}.png".format(order_number)
    page.locator("#robot-preview-image").screenshot(path=screenshot_path)
    return screenshot_path



def embed_screenshot_to_receipt(screenshot_path, pdf_path):
    pdf = PDF()
    pdf.add_watermark_image_to_pdf(image_path=screenshot_path, 
                                   source_path=pdf_path, 
                                   output_path=pdf_path)

def archive_receipts():
    """Archives all the receipt pdfs into a single zip archive"""
    lib = Archive()
    lib.archive_folder_with_zip("./output/receipts", "./output/receipts.zip")

def go_to_next_order():
    page = browser.page()
    page.click("button:text('Order another robot')")