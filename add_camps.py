import sqlite3
from db import DB_NAME

# Camp format:
# (camp_name, city, area, address, phone, email, google_maps_link, active_status)

camps = [
    # ---------------- Ghaziabad ----------------
    (
        'MMG District Hospital Blood Bank',
        'Ghaziabad',
        'Nehru Nagar',
        'MMG District Hospital, Nehru Nagar, Ghaziabad, UP',
        '01202730038',
        'mmg.bloodbank@dummy.com',
        '',
        1
    ),
    (
        'Yashoda Hospital Blood Bank',
        'Ghaziabad',
        'Kaushambi',
        'Yashoda Hospital, Kaushambi, Ghaziabad, UP',
        '9711103446',
        'yashodakaushambibb@gmail.com',
        '',
        1
    ),
    (
        'Vaishali Community Blood Center',
        'Ghaziabad',
        'Vaishali',
        'Vaishali Sector 3, Ghaziabad, UP',
        '9876500033',
        'vaishali.camp@dummy.com',
        '',
        1
    ),
    (
        'Indirapuram Blood Donation Camp',
        'Ghaziabad',
        'Indirapuram',
        'Indirapuram, Ghaziabad, UP',
        '9876500044',
        'indirapuram.camp@dummy.com',
        '',
        1
    ),
    (
        'Raj Nagar Extension Camp',
        'Ghaziabad',
        'Raj Nagar Extn',
        'Raj Nagar Extension, Ghaziabad, UP',
        '9876500055',
        'rajnagar.camp@dummy.com',
        '',
        1
    ),
    (
        'Kavi Nagar Red Cross Camp',
        'Ghaziabad',
        'Kavi Nagar',
        'Kavi Nagar, Ghaziabad, UP',
        '9876500066',
        'kavinagar.camp@dummy.com',
        '',
        1
    ),
    (
        'Vasundhara Blood Support Center',
        'Ghaziabad',
        'Vasundhara',
        'Vasundhara Sector 10, Ghaziabad, UP',
        '9876500077',
        'vasundhara.camp@dummy.com',
        '',
        1
    ),
    (
        'Crossing Republic Donation Center',
        'Ghaziabad',
        'Crossing Republic',
        'Crossing Republic, Ghaziabad, UP',
        '9876500088',
        'crossing.camp@dummy.com',
        '',
        1
    ),
    (
        'Loni Civil Hospital Unit',
        'Ghaziabad',
        'Loni',
        'Civil Hospital Loni, Ghaziabad, UP',
        '9876500099',
        'loni.hospital@dummy.com',
        '',
        1
    ),
    (
        'Sanjay Nagar Blood Camp',
        'Ghaziabad',
        'Sanjay Nagar',
        'Sanjay Nagar, Ghaziabad, UP',
        '9876500100',
        'sanjaynagar.camp@dummy.com',
        '',
        1
    ),
    (
        'Govindpuram Donation Camp',
        'Ghaziabad',
        'Govindpuram',
        'Govindpuram, Ghaziabad, UP',
        '9876500111',
        'govindpuram.camp@dummy.com',
        '',
        1
    ),
    (
        'Shastri Nagar Blood Camp',
        'Ghaziabad',
        'Shastri Nagar',
        'Shastri Nagar, Ghaziabad, UP',
        '9876500122',
        'shastri.camp@dummy.com',
        '',
        1
    ),
    (
        'Modinagar Support Camp',
        'Ghaziabad',
        'Modinagar',
        'Modinagar, Ghaziabad, UP',
        '9876500133',
        'modinagar.camp@dummy.com',
        '',
        1
    ),
    (
        'Muradnagar Donation Center',
        'Ghaziabad',
        'Muradnagar',
        'Muradnagar, Ghaziabad, UP',
        '9876500144',
        'muradnagar.camp@dummy.com',
        '',
        1
    ),
    (
        'Vijay Nagar Blood Support',
        'Ghaziabad',
        'Vijay Nagar',
        'Vijay Nagar, Ghaziabad, UP',
        '9876500155',
        'vijaynagar.camp@dummy.com',
        '',
        1
    ),
    (
        'Sahibabad Blood Donation Camp',
        'Ghaziabad',
        'Sahibabad',
        'Sahibabad Industrial Area, Ghaziabad, UP',
        '9876500166',
        'sahibabad.camp@dummy.com',
        '',
        1
    ),
    (
        'Hapur Road Emergency Blood Center',
        'Ghaziabad',
        'Hapur Road',
        'Hapur Road, Ghaziabad, UP',
        '9876500177',
        'hapurroad.camp@dummy.com',
        '',
        1
    ),
    (
        'Dasna Blood Support Camp',
        'Ghaziabad',
        'Dasna',
        'Dasna, Ghaziabad, UP',
        '9876500188',
        'dasna.camp@dummy.com',
        '',
        1
    ),
    (
        'Duhai Donation Camp',
        'Ghaziabad',
        'Duhai',
        'Duhai, Ghaziabad, UP',
        '9876500199',
        'duhai.camp@dummy.com',
        '',
        1
    ),
    (
        'Wave City Blood Camp',
        'Ghaziabad',
        'Wave City',
        'Wave City NH-24, Ghaziabad, UP',
        '9876500200',
        'wavecity.camp@dummy.com',
        '',
        1
    ),
    (
        'Red Cross Camp - City Center',
        'Ghaziabad',
        'Raj Nagar',
        'Community Hall, Raj Nagar, Ghaziabad',
        '9000000001',
        'ghz.redcross@dummy.com',
        '',
        1
    ),
    (
        'Shakti Blood Bank Camp',
        'Ghaziabad',
        'Vasundhara',
        'Near Metro Gate 2, Vasundhara, Ghaziabad',
        '9000000002',
        'vasu.camp@dummy.com',
        '',
        1
    ),

    # ---------------- Noida ----------------
    (
        'LifeLine Donation Drive',
        'Noida',
        'Sector 62',
        'Tech Park Ground, Sector 62, Noida',
        '9000000003',
        'noida62.camp@dummy.com',
        '',
        1
    ),
    (
        'City Hospital Blood Camp',
        'Noida',
        'Sector 18',
        'City Hospital, Sector 18, Noida',
        '9000000004',
        'noida18.hosp@dummy.com',
        '',
        1
    ),
    (
        'Fortis Noida Blood Support Camp',
        'Noida',
        'Sector 62',
        'Fortis Hospital Area, Sector 62, Noida',
        '9000000011',
        'fortis62.camp@dummy.com',
        '',
        1
    ),
    (
        'Noida Sector 63 Donation Camp',
        'Noida',
        'Sector 63',
        'Industrial Area, Sector 63, Noida',
        '9000000012',
        'noida63.camp@dummy.com',
        '',
        1
    ),
    (
        'Noida Sector 137 Emergency Camp',
        'Noida',
        'Sector 137',
        'Community Center, Sector 137, Noida',
        '9000000013',
        'noida137.camp@dummy.com',
        '',
        1
    ),
    (
        'Noida Sector 76 Blood Camp',
        'Noida',
        'Sector 76',
        'Residential Welfare Center, Sector 76, Noida',
        '9000000014',
        'noida76.camp@dummy.com',
        '',
        1
    ),
    (
        'Noida Sector 50 Blood Support Center',
        'Noida',
        'Sector 50',
        'Market Complex, Sector 50, Noida',
        '9000000015',
        'noida50.camp@dummy.com',
        '',
        1
    ),

    # ---------------- Muradnagar ----------------
    (
        'Muradnagar Community Health Support Camp',
        'Ghaziabad',
        'Muradnagar',
        'Main Road, Muradnagar, Ghaziabad, UP',
        '9000000016',
        'muradnagar.health@dummy.com',
        '',
        1
    ),
    (
        'Muradnagar Railway Road Blood Camp',
        'Ghaziabad',
        'Muradnagar',
        'Railway Road, Muradnagar, Ghaziabad, UP',
        '9000000017',
        'muradnagar.railway@dummy.com',
        '',
        1
    ),
    (
        'Muradnagar Emergency Blood Help Desk',
        'Ghaziabad',
        'Muradnagar',
        'CHC Area, Muradnagar, Ghaziabad, UP',
        '9000000018',
        'muradnagar.helpdesk@dummy.com',
        '',
        1
    ),

    # ---------------- Modinagar ----------------
    (
        'Modinagar City Blood Camp',
        'Ghaziabad',
        'Modinagar',
        'City Center, Modinagar, Ghaziabad, UP',
        '9000000019',
        'modinagar.city@dummy.com',
        '',
        1
    ),
    (
        'Modinagar Hospital Donation Center',
        'Ghaziabad',
        'Modinagar',
        'Hospital Road, Modinagar, Ghaziabad, UP',
        '9000000020',
        'modinagar.hospital@dummy.com',
        '',
        1
    ),
    (
        'Modinagar Community Blood Support',
        'Ghaziabad',
        'Modinagar',
        'Community Hall, Modinagar, Ghaziabad, UP',
        '9000000021',
        'modinagar.community@dummy.com',
        '',
        1
    ),

    # ---------------- Other cities ----------------
    (
        'Hope Foundation Camp',
        'Delhi',
        'Laxmi Nagar',
        'School Ground, Laxmi Nagar, Delhi',
        '9000000005',
        'del.laxmi@dummy.com',
        '',
        1
    ),
    (
        'Jan Kalyan Blood Camp',
        'Delhi',
        'Dwarka',
        'Sector 10 Market, Dwarka, Delhi',
        '9000000006',
        'del.dwarka@dummy.com',
        '',
        1
    ),
    (
        'Sanjeevani Camp',
        'Meerut',
        'Modipuram',
        'Community Center, Modipuram, Meerut',
        '9000000007',
        'meerut.modi@dummy.com',
        '',
        1
    ),
    (
        'CarePlus Donation Camp',
        'Meerut',
        'Shastri Nagar',
        'Park, Shastri Nagar, Meerut',
        '9000000008',
        'meerut.shastri@dummy.com',
        '',
        1
    ),
    (
        'Nayi Disha Camp',
        'Hapur',
        'Gandhi Nagar',
        'Town Hall, Gandhi Nagar, Hapur',
        '9000000009',
        'hapur.gandhi@dummy.com',
        '',
        1
    ),
    (
        'Seva Blood Camp',
        'Bulandshahr',
        'Civil Lines',
        'Sports Complex, Civil Lines, Bulandshahr',
        '9000000010',
        'bns.civil@dummy.com',
        '',
        1
    ),
]

conn = sqlite3.connect(DB_NAME)
cur = conn.cursor()

cur.execute("""
    CREATE TABLE IF NOT EXISTS camps (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        camp_name TEXT NOT NULL,
        city TEXT NOT NULL,
        area TEXT,
        address TEXT NOT NULL,
        phone TEXT NOT NULL,
        email TEXT,
        google_maps_link TEXT,
        active_status INTEGER DEFAULT 1,
        created_at TEXT DEFAULT (datetime('now')),
        updated_at TEXT
    )
""")

for camp in camps:
    camp_name, city, area, address, phone, email, google_maps_link, active_status = camp

    cur.execute("""
        SELECT id FROM camps
        WHERE camp_name = ? AND area = ?
    """, (camp_name, area))

    exists = cur.fetchone()

    if exists:
        cur.execute("""
            UPDATE camps
            SET city = ?,
                address = ?,
                phone = ?,
                email = ?,
                google_maps_link = ?,
                active_status = ?,
                updated_at = datetime('now')
            WHERE camp_name = ? AND area = ?
        """, (
            city,
            address,
            phone,
            email,
            google_maps_link,
            active_status,
            camp_name,
            area
        ))
    else:
        cur.execute("""
            INSERT INTO camps (
                camp_name, city, area, address, phone, email, google_maps_link, active_status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, camp)

conn.commit()
conn.close()

print("Camps inserted/updated successfully")
