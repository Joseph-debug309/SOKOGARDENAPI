# Import flask and its components
from flask import *
import os
from flask_cors import CORS

# import the pymysql module- it helps us to create a connection btwn python flask and mysql
import pymysql

# create an flask application and give it a name
app = Flask(__name__)


# configure the location to where your product images will be saved on your application
app.config["UPLOAD_FOLDER"] = "static/images"

# Below is the signup route
@app.route("/api/signup", methods = ["POST"])
def signup():
    if request.method == "POST":
        # Extract diffrent details entered on the form
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]
        phone = request.form["phone"]

        # by use of the print function lets use all those detalils sent with the upcoming request
        # print(username, email, password, phone)

        # establish a connection btwn flask/python and mysql
        connection = pymysql.connect(host="mysql-josephdebug.alwaysdata.net", user="josephdebug", password="modcom1234", database="josephdebug_sokogarden")



        # create a cursor to excecute the sql queries
        cursor = connection.cursor()

        #structure an sql to insert details from the form.
        # %s is a placeholder - a placeholder stands in places of actual values i.e we shall replace them later
        sql = "INSERT INTO users(username,email,phone,password) VALUES(%s, %s, %s, %s)"


        # create a tuple that will hold the data gotten from the form
        data = (username, email, phone, password)


        # By use of the cursor, excecute the sql as you replace the placeholder with actual values
        cursor.execute(sql, data)

        #Commit the changes to the database
        connection.commit()


        return jsonify({ "message" : "User registered succesfully"})




# Below is the login/signup route
@app.route("/api/signin", methods = ["POST"])
def signin():
    if request.method == "POST":
       email = request.form["email"] 
       password = request.form["password"]


       # print out the details entered
    #print(email ,password)

    #create/establish a connection  to the database
    connection = pymysql.connect(host="mysql-josephdebug.alwaysdata.net", user = "josephdebug", password = "modcom1234" , database = "josephdebug_sokogarden")


    #Create a cursor
    cursor = connection.cursor()

    #Structure the sql query that will check whether the email and password entered are correct.
    sql = "SELECT * FROM users WHERE email = %s AND password = %s" 


    #Put the data received from the form into a tuple
    data = (email, password)

    # by use of the cursor execute the sql
    cursor.execute(sql, data)

    
    # check whether there are rows returned and store the same on a variable
    count = cursor.rowcount


    # If there are records returned it means the password and email. otherwise they are wrong
    if count == 0:
        return jsonify({"message" : "Login failed"})
    else:
        #There must be a user so we create a variable that will hold the details of the user fetched from the database
        user = cursor.fetchone()
        # return the details to the frontend as well as a message
        return jsonify({"Message" : "User logged in sucessfully", "user" : user})





# Below is the route for adding the products
@app.route("/api/add_product", methods = (["POST"]))
def Addproducts():
    if request.method == "POST":


        # Extract data entered on the form
        product_name = request.form["product_name"]
        product_description = request.form["product_description"]
        product_cost = request.form["product_cost"]
        # for the product photo, we shall fetch it for the files as shown below
        product_photo = request.files["product_photo"]

        # extract the filename of the product photo
        filename = product_photo.filename

        # By use of the OS module, we can extract the file path where the image is currently saved.
        photo_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)

        # save the product photo to the new location
        product_photo.save(photo_path)

        # print them out to test whether they are working
        # print(product_name, product_description, product_cost, product_photo)

        # establish a connection to the db
        connection = pymysql.connect(host = "mysql-josephdebug.alwaysdata.net", user = "josephdebug", password ="modcom1234", database = "josephdebug_sokogarden")

        #create a cursor
        cursor = connection.cursor()

        #structure the sql query that will insert the product details to the database
        sql = "INSERT INTO product_details(product_name, product_description, product_cost, product_photo) VALUES (%s, %s, %s, %s)"

        # create a tuple that will hold data from the current held onto the diffrent variables declared
        data = (product_name, product_description, product_cost, filename)

        #use the cursor to execute the sql as you replace the placeholders with the actual data.
        cursor.execute(sql, data)

        # commit changes to the database
        connection.commit()





        return jsonify({"message" : "product added successfully"})



# Below is the route for fetching products
@app.route("/api/get_products")
def get_products():

    # Create a connection with the database#
    connection = pymysql.connect(host="mysql-josephdebug.alwaysdata.net",user="josephdebug",password ="modcom1234",database="josephdebug_sokogarden")

    # We create a cursor
    cursor = connection.cursor(pymysql.cursors.DictCursor)

    # We structure a query to fetch all products from the table product details
    sql = "Select * FROM product_details"

    # Excecute the query
    cursor.execute(sql)

    # Create a variable that will hold the data fetched from the table
    products = cursor.fetchone()


    return jsonify(products)

# Mpesa Payment Route/Endpoint 
import requests
import datetime
import base64
from requests.auth import HTTPBasicAuth
 
@app.route('/api/mpesa_payment', methods=['POST'])
def mpesa_payment():
    if request.method == 'POST':
        amount = request.form['amount']
        phone = request.form['phone']
        # GENERATING THE ACCESS TOKEN
        # create an account on safaricom daraja
        consumer_key = "GTWADFxIpUfDoNikNGqq1C3023evM6UH"
        consumer_secret = "amFbAoUByPV2rM5A"
 
        api_URL = "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials"  # AUTH URL
        r = requests.get(api_URL, auth=HTTPBasicAuth(consumer_key, consumer_secret))
 
        data = r.json()
        access_token = "Bearer" + ' ' + data['access_token']
 
        #  GETTING THE PASSWORD
        timestamp = datetime.datetime.today().strftime('%Y%m%d%H%M%S')
        passkey = 'bfb279f9aa9bdbcf158e97dd71a467cd2e0c893059b10f78e6b72ada1ed2c919'
        business_short_code = "174379"
        data = business_short_code + passkey + timestamp
        encoded = base64.b64encode(data.encode())
        password = encoded.decode('utf-8')
 
        # BODY OR PAYLOAD
        payload = {
            "BusinessShortCode": "174379",
            "Password": "{}".format(password),
            "Timestamp": "{}".format(timestamp),
            "TransactionType": "CustomerPayBillOnline",
            "Amount": amount,  # use 1 when testing
            "PartyA": phone,  # change to your number
            "PartyB": "174379",
            "PhoneNumber": phone,
            "CallBackURL": "https://modcom.co.ke/api/confirmation.php",
            "AccountReference": "account",
            "TransactionDesc": "account"
        }
 
        # POPULAING THE HTTP HEADER
        headers = {
            "Authorization": access_token,
            "Content-Type": "application/json"
        }
 
        url = "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest"  # C2B URL
 
        response = requests.post(url, json=payload, headers=headers)
        print(response.text)
        return jsonify({"message": "Please Complete Payment in Your Phone and we will deliver in minutes"})



# run the application
# app.run(debug=True)