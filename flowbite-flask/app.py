import sqlite3, string, re # Imports SQLite and string and re 
from flask import Flask, render_template, request, redirect # Imports Flask and the stuff relevant, within flask, that the program requires to function. 
from datetime import datetime


conn = sqlite3.connect('allinformation.db', check_same_thread=False)# Creates the databse for the tables to be created and information to be stpred on them. 


c = conn.cursor()

# The database table which contains the users sensitive and other information.
c.execute(''' CREATE TABLE IF NOT EXISTS account(
			   id integer PRIMARY KEY UNIQUE,
			   email text, 
			   password text,
			   datesbooked text,
			   datesbooked_id integer,
			   results integer
			   ); ''')

# The database table which contains the appointments avalible to the user and will be marked as removed once removed. 
c.execute(''' CREATE TABLE IF NOT EXISTS booking(
				id integer PRIMARY KEY UNIQUE, 
				appointment text,
		  		account_id integer, 
				FOREIGN KEY (account_id) REFERENCES account(id)
				); ''')

# The database tabel which contains the information of the products. 
c.execute(''' CREATE TABLE IF NOT EXISTS products(
				id integer PRIMARY KEY UNIQUE, 
				products text,
				description text,
		  		quantity integer,
				price integer
				); ''')

# Line 39-53 allows the program to insert dates for the user to choose from, and without it inserting twice everytime its run. 
c.execute(''' CREATE UNIQUE INDEX IF NOT EXISTS appointmentNoRepeat ON booking (appointment); ''')
c.execute(''' CREATE UNIQUE INDEX IF NOT EXISTS productDetail ON products (products, description, quantity, price); ''')

c.execute(''' INSERT OR REPLACE INTO booking (appointment) 
			  VALUES ('24-02-2002'), 
			         ('30-01-2010'),
					 ('01-05-2017'),
					 ('15-06-2012'); ''')
conn.commit()

c.execute(''' INSERT OR REPLACE INTO products (products, description, quantity, price) 
			  VALUES ('Solar Panel','Solar panel providing non-stop power for Tapo 400 series security cameras. Mounting bracket can be adjusted through 360° in order to get direct sunlight at any time of the year. IP65 weatherproof protection from rain and dust. Supplied with 4m cable for versatile installation.','1000','£40'), 
			         ('EV Charging Station','Commercial electric vehicle charging stations for cafes, restaurants, and other businesses. Will help you attract e car-driving customers and create an eco-friendly image. Perfect for workplace EV charging facilities. Here, we offer the best of Auto-E products. Fast or super fast. AC or DC output. Select one with features that fit your needs. Buy it and let your business benefit.','5000','£1,150'),
					 ('Smart Home Management System ','A smart home management system, also known as home automation or domotics, uses technology to control and monitor various home functions and appliances. It allows for the remote control of lighting, heating, security systems, and other devices through a networked system, often using a smartphone or other device. This system can automate tasks, create personalized routines, and provide convenience and cost savings for the homeowner.','2000','£3,547'); ''')
conn.commit()

app = Flask(__name__)



# Register page, allows the user to register and adds information to the account database table. 
@app.route("/", methods=['POST','GET'])
def register():
	if request.method == 'POST':
		registerEmail = request.form.get("email_address")
		registerPassword = request.form.get("password")
		checkpassword = request.form.get("confirmpassword")
		if registerPassword == checkpassword:
			if "!" in registerPassword or "#" in registerPassword or "@" in registerPassword or "?" in registerPassword:
				c.execute('''  INSERT INTO account (email, password) VALUES (?, ?)''', (registerEmail, registerPassword))
				conn.commit()
				c.execute('SELECT id FROM account WHERE email == (?) AND password == (?)', (registerEmail, registerPassword))
				userid = c.fetchone()
				return redirect("/login")
			else:
				error = "Please try again."
				return render_template("register.html", message=error)
    
	return render_template("register.html")

# Login page, allows the user to log into the website and selects the information on the account database table and compares it to the inputted field.
@app.route("/login", methods=['POST','GET'])
def login():
	if request.method == 'POST':
		loginEmail = request.form.get("email_address")
		loginPassword = request.form.get("password")
		if loginEmail == "admin@admin" and loginPassword == "admin123":
			return redirect("/admin")
		c.execute('SELECT * FROM account WHERE email == (?) AND password == (?)', (loginEmail, loginPassword))
		row = c.fetchone()
		c.execute('SELECT id FROM account WHERE email == (?) AND password == (?)', (loginEmail, loginPassword))
		global userid
		userid = c.fetchone()
		if row is not None:
			return redirect("/home")
	return render_template("login.html")


# Home page, contains inforamtion about the company and its features. 
@app.route("/home", methods=['POST','GET'])
def home():
	return render_template("home.html")

# Account Page, displays the users information.
@app.route("/account", methods=['POST','GET'])
def account():
	global userid
	print(userid)
	c.execute('SELECT email FROM account WHERE id == (?)',(userid))
	email = c.fetchone()
	c.execute('SELECT password FROM account WHERE id == (?)',(userid))
	password = c.fetchone()
	
	return render_template("account.html", email=email, password=password)

# Navbar HTML inheritance, allows the Navbar to be used by other HTML pages without writing the code over and over again.
@app.route("/navbar", methods=['POST','GET'])
def navbar():
	return render_template("navbar.html")

# Booking page, allows the user to book appointments by grabbing the information from the booking database table. 
@app.route("/booking", methods=['POST','GET'])
def booking():
	c.execute('SELECT appointment FROM booking')
	appointments = c.fetchall()
	
	if request.method == 'POST':
		datechosen = request.form.get("datesubmit")
		length = len(datechosen)
		if length != 10:
			return render_template("booking.html", dates=appointments)
		elif length == 10:
			c.execute('SELECT appointment FROM booking WHERE appointment == (?) ', (datechosen,))
			grabdate = c.fetchone()
			if grabdate is not None:
				c.execute('DELETE FROM booking WHERE appointment == (?)', (datechosen,))
				print(userid)
				c.execute(f'INSERT INTO account (datesbooked, datesbooked_id) VALUES ("{datechosen}", "{userid}") ')
				conn.commit()
				message = "Appointment booked successfully!"
				print(message)
				return render_template("booking.html", text=message, dates=appointments)
			else:
				return render_template("booking.html", dates=appointments)
		
		return render_template("booking.html")
	
	return render_template("booking.html", dates=appointments)

# Admin page, allows the client to add dates or product, name, description, quantity and price.
@app.route("/admin", methods=['POST','GET'])
def admin():
	if request.method == 'POST':
		getdate = request.form.get("date")
		getname = request.form.get("name")
		getdescription = request.form.get("description")
		getamount = request.form.get("quantity")
		getprice = request.form.get("price")
		print(getdate)
		if getdate is not None and getname is not None and getdescription is not None and getamount is not None and getprice is not None:
			if len(getdate) == 10:
				c.execute(''' INSERT INTO booking(appointment) VALUES (?) ''', (getdate,))
				c.execute(''' INSERT INTO products(products, description, quantity, price) VALUES (?,?,?,?) ''', (getname, getdescription, getamount, getprice))
				conn.commit()
			else:
				print("Try again!")
				ta = "Try again"
				return render_template("admin.html", tryagain=ta)

	return render_template("admin.html")

# Calculator page, displays the questions and grabs the value of each indivdual question and assigns a variable. 
@app.route("/calculator", methods=['POST','GET'])
def calculator():
	if request.method == 'POST':
		global q1, q2, q3a, q3, q4, q5, q6, q7, q8, q9, q10

		oq1 = request.form.get("pplhouse")#
		q2 = request.form.get("transport")#
		oq3 = request.form.get("carstotal")#
		oq3a = request.form.get("carmile")#
		q4 = request.form.get("heatingtype")#
		oq5 = request.form.get("heatinghours")#
		q6 = request.form.get("stovetype")#
		q7 = request.form.get("oventype")#
		oq8 = request.form.get("stoveoventotal")#
		oq9 = request.form.get("mealscooked")#
		oq10 = request.form.get("electricitytotal")#
		

		q1 = int(float(oq1))
		q3 = int(float(oq3))
		q3a = int(float(oq3a))
		q5 = int(float(oq5))
		q8 = int(float(oq8))
		q9 = int(float(oq9))
		q10 = int(float(oq10))
		
		return redirect("/results")

	return render_template("calculator.html")

# Results page, gets the questions from calculator function and calculates the answer and then displays it to the user with a compartive statement, showing what the amount is equal or grater than. 
@app.route("/results", methods=['POST','GET'])
def results():
	powertot = 0
	typeof = ""

	if q2 == "car":
		miletot = ((q3a)*400)#
		cartot = ((q3)*(miletot))

	if q4 != "nothing":
		if q4 == "gas":
			gastot = ((q5)*215)
			if gastot is not None:
				powertot = powertot + gastot

		elif q4 == "oil":
			oiltot = ((q5)*320)
			if oiltot is not None:
				powertot = powertot + oiltot

		elif q4 == "coal":
			coaltot = ((q5)*630)
			if coaltot is not None:
				powertot = powertot + coaltot

		elif q4 == "electric":
			electot = ((q5)*256)
			if electot is not None:
				powertot = powertot + electot

	if q6 != "nothing" and q7 != "nothing":
		if q6 == "gas" and q7 == "gas":
			ggtot = ((q8)*420)
			if ggtot is not None:
				powertot = powertot + ggtot

		elif q6 == "gas" and q7 == "electric":
			getot = ((q8)*300)
			if getot is not None:
				powertot = powertot + getot

		elif q6 == "electric" and q7 == "electric":
			eetot = ((q8)*300)
			if eetot is not None:
				powertot = powertot + eetot

		elif q6 == "electric" and q7 == "gas":
			egtot = ((q8)*400)
			if egtot is not None:
				powertot = powertot + egtot

	if q9 is not None:
		mealtot = ((q9)*8200)
	if q10 is not None:
		powertot = ((q10)*200)
	
	oktot = powertot + cartot + mealtot
	goodtot = ((oktot)*52)
	ultimatetotal = ((goodtot)/1000)

	if ultimatetotal <= 1000:
		typeof = "like making 16 cups of tea, driving 7km or 70 euros."
	elif ultimatetotal <= 5000:
		typeof = "like making 80 cups of tea, driving 35km, 350 euros or 9 passenger round trips to Munich."
	elif ultimatetotal <= 400: 
		typeof = "being a good boy"
	elif ultimatetotal <= 10000:
		typeof = "like making 160 cups of tea, driving 70km, 700 euros or 18 passenger round trips to Munich."
	elif ultimatetotal <= 15000:
		typeof = "like making 240 cups of tea, driving 105km, 1050 euros or 27 passenger round trips to Munich."
	elif ultimatetotal <= 20000:
		typeof = "like making 320 cups of tea, driving 140km, 1400 euros or 36 passenger round trips to Munich."
	else:
		typeof = "absoultey horrendous."

	return render_template("results.html", total=ultimatetotal, group=typeof)

# Product page, grabs the information from the product database and displays it on the product page. 
@app.route("/product", methods=['POST','GET'])
def product():
	c.execute("SELECT products, description, quantity, price FROM products")
	allproduct = c.fetchall()

	clean_product = [
        tuple(re.sub(f"[{re.escape(string.punctuation)}]", "", str(value)) for value in row)
        for row in allproduct
    ]
	print(clean_product)
		
	return render_template("product.html", allproduct=clean_product)


if __name__ == '__main__':
	app.run(debug=True)

conn.close()