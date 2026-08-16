{
    "name": "Telegram Business Notifications",
    "version": "19.0.1.0.0",
    "summary": "Instant Telegram alerts for new sale orders and CRM leads",
    "description": """
Telegram Business Notifications
===============================
Get instant Telegram messages when key business events happen in Odoo:

* New Sale Order
* Sale Order confirmed
* New CRM Lead / Opportunity

Features
--------
* Simple setup: bot token + chat ID, no code
* Fully customizable message templates per event
* Rich, formatted messages with a link to open the record in Odoo
* Built-in "Send test message" button
* Non-blocking: a Telegram outage never breaks your orders
""",
    "author": "Kozimjon Hamidjonov",
    "website": "https://erp.kitobxazina.uz",
    "category": "Productivity",
    "license": "LGPL-3",
    "depends": ["sale", "crm"],
    "data": [
        "views/res_config_settings_views.xml",
    ],
    "images": ["static/description/banner.png"],
    "installable": True,
    "application": False,
}
