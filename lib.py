from flask import Flask, flash, jsonify, render_template, request, session
from flask_mysqldb import MySQL
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'your secret key'

app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB'] = 'department library'

mysql = MySQL(app)

users = {
    'root': generate_password_hash('root')
}

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/navigate/<int:m>')
def navigate_library(m):
    if m == 1:
        return render_template('index.html')
    elif m == 2:
        return render_template('deptlogin.html')
    elif m == 3:
        return render_template('about.html')
    elif m == 4:
        return render_template('lending.html')
    elif m == 5:
        return render_template('return.html')
    elif m == 6:
        return render_template('book_management.html')
    elif m == 7:
        return render_template('student_mangement.html')
    elif m == 8:
        return render_template('logs.html')
    elif m == 9:
        return render_template('student_login.html')
    elif m==10:
        return render_template('publisher.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')
    password = request.form.get('password')

    if not (username and password ):
            return 'Fill all fields!'

    if username in users and check_password_hash(users[username], password):
        session['username'] = username
        return render_template('/main.html')
    else:
        return 'Invalid username or password'

@app.route('/logout')
def logout():
    session.pop('username', None)
    return render_template('/index.html')

@app.route('/student_signup', methods=['POST'])
def student_signup():
    uname = request.form.get('uname').upper()
    usn = request.form.get('usn').upper()
    email = request.form.get('email')
    sem = request.form.get('sem')
    pwd = request.form.get('pwd')

    if not (uname and usn and email and sem and pwd):
            return 'Fill all fields!'
    
    cursor = mysql.connection.cursor()

    cursor.execute("SELECT * FROM student WHERE USN = %s", (usn,))
    existing_student = cursor.fetchone()
    if existing_student:
        cursor.close()
        return 'Student Already Exists!'

    cursor.execute(''' INSERT INTO student(NAME,USN,EMAIL,SEM,PASSWORD) VALUES(%s,%s,%s,%s,MD5(%s))''',(uname,usn,email,sem,pwd))
    mysql.connection.commit()
    cursor.close()
    
    return render_template('/student_login.html')

@app.route('/lend_book', methods=['POST'])
def lend_book():
    usn = request.form.get('usn')
    isbn = request.form.get('isbn')
    due_date = request.form.get('dueDate')

    cur = mysql.connection.cursor()

    cur.execute("SELECT ISBN FROM lending WHERE USN = %s", (usn,))
    existing_lend = cur.fetchone()
    if existing_lend:
        cur.close()
        return 'Book Already Lent to Student!'

    cur.execute("INSERT INTO lending (DATE_OUT, DATE_DUE, ISBN, USN) VALUES (%s, %s, %s, %s)",
                (datetime.now().date(), due_date, isbn, usn))
    mysql.connection.commit()

    cur.execute("UPDATE book SET NO_OF_COPIES = NO_OF_COPIES - 1 WHERE ISBN = %s", (isbn,))
    mysql.connection.commit()
    cur.close()

    return 'Book Lended Successfully!'

@app.route('/getstudents', methods=['POST'])
def get_students():
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT USN FROM student")
    students = cursor.fetchall()
    cursor.close()

    options = ''.join([f"<option value='{student[0]}'>{student[0]}</option>" for student in students])
    return options

@app.route('/book_show', methods=['GET', 'POST'])
def book_show():
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT ISBN, TITTLE FROM book WHERE NO_OF_COPIES > 0")
    books = cursor.fetchall()
    cursor.close()

    options = ''.join([f"<option value='{book[0]}'>{book[1]}</option>" for book in books])
    return options

@app.route('/add_student', methods=['POST'])
def add_student():
    usn = request.form.get('usn').upper()
    name = request.form.get('sname').upper()
    email = request.form.get('mail')
    sem = request.form.get('sem')
    pwd = request.form.get('pwd')

    if not (usn and name and email and sem and pwd):
        return 'Fill all fields!'

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM student WHERE USN = %s", (usn,))
    existing_student = cur.fetchone()
    if existing_student:
        cur.close()
        return 'Student Already Exists!'
    
    cur.execute("INSERT INTO student(USN, NAME, EMAIL, SEM,PASSWORD) VALUES(%s, %s, %s, %s,MD5(%s))", (usn, name, email, sem,pwd))
    mysql.connection.commit()
    cur.close()
    
    return 'Student Added Successfully!'
    #return render_template('/student_mangement.html')

@app.route('/stushow', methods =['GET', 'POST'])
def stushow():
    
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT USN,NAME,EMAIL,SEM FROM student")
    row_headers=[x[0] for x in cursor.description] 
    DBData = cursor.fetchall() 
    cursor.close()
    json_data=[]
    rstr="<table border><tr>"
    for r in row_headers:
        rstr=rstr+"<th>"+r+"</th>"
    rstr=rstr+"<th>Update</th><th>Delete</th></tr>"
    cnt=0
    usn=-1
    for result in DBData:
        cnt=0
        ll=['A','B','C','D','E','F','G','H','I','J','K']
        for row in result:
            if cnt==0:
                usn=row
                rstr=rstr+"<td>"+str(row)+"</td>" 
            else:
                rstr=rstr+"<td>"+"<input type=text id="+str(ll[cnt])+str(usn)+" value=\""+str(row)+"\"></td>"     
            cnt+=1
            
        rstr+="<td><a ><i class=\"fa fa-edit\" aria-hidden=\"true\" onclick=supdate('"+str(usn)+"')></i></a></td>"
        rstr+="<td><a ><i class=\"fa fa-trash\" aria-hidden=\"true\" onclick=sdel('"+str(usn)+"')></i></a></td>"
        
        rstr=rstr+"</tr>"
    
    rstr=rstr+"</table>"
    rstr=rstr+'''
    <script>
    function supdate(usn)
    {
       name=$("#B"+usn).val();
       email=$("#C"+usn).val();
       sem=$("#D"+usn).val();
       $.ajax({
        url: \"/stuupdate\",
        type: \"POST\",
        data: {usn:usn,name:name,email:email,sem:sem},
        success: function(data){    
        alert(data);
        loadstu();
        }
       });
    }
   
    function sdel(usn)
    {
    $.ajax({
        url: \"/studelete\",
        type: \"POST\",
        data: {usn:usn},
        success: function(data){
            alert(data);
            loadstu();
        }
        });
    }
    function loadstu(){

       $.ajax({
        url: 'http://127.0.0.1:5000/stushow',
        type: 'POST',
        success: function(data){
          $('#viewStu').html(data);
        }
      });
    }
    
    
    </script>

'''
    return rstr


@app.route('/stuupdate', methods=['GET', 'POST'])

def stuupdate():
    usn=request.form.get('usn')
    name=request.form.get('name')
    email=request.form.get('email')
    sem=request.form.get('sem')

    if not (usn and name and email and sem ):
        return 'Fill all fields!'
    
    cursor = mysql.connection.cursor()
    cursor.execute(''' UPDATE student SET NAME=%s,EMAIL=%s,SEM=%s  WHERE USN=%s''',(name,email,sem,usn))
    mysql.connection.commit()
    cursor.close()
    return "Student Updated successfully"

@app.route('/studelete', methods =['GET', 'POST'])
def studelete():
    
    usn=request.form.get('usn')
    cursor = mysql.connection.cursor()
    cursor.execute(''' DELETE FROM student WHERE USN=%s''',(usn,))
    mysql.connection.commit()
    cursor.close()
    return "Student Deleted Successfully"

@app.route('/add_book', methods=['GET', 'POST'])
def add_book():
    if request.method == 'POST':
        isbn = request.form.get('isbn')
        title = request.form.get('bname')
        author = request.form.get('aname')
        price = request.form.get('price') 
        no_of_copies = request.form.get('nob')
        pub_id = request.form.get('pid')

        if not (isbn and title and author and price and no_of_copies):
            return 'Fill all fields!'

        if int(no_of_copies) < 0:
            return "Enter the No of Books in Positive Number"
        
        cur = mysql.connection.cursor()

        cur.execute("SELECT * FROM book WHERE ISBN = %s", (isbn,))
        existing_book = cur.fetchone()
        if existing_book:
            cur.close()
            return 'Book Already Exists!'
        
        cur.execute("INSERT INTO book(ISBN, TITTLE, AUTHOR, PRICE, NO_OF_COPIES, PID) VALUES(%s, %s, %s, %s, %s, %s)", (isbn, title, author, price, no_of_copies, pub_id))
        mysql.connection.commit()
        cur.close()

        return 'Book Added Successfully!'
        #return render_template('/book_management.html')
    
    elif request.method == 'GET':
        
        return render_template('book_management.html')

@app.route('/add_pub', methods=['POST'])
def add_pub():
    pub_id = request.form.get('pid')
    pub_name = request.form.get('pname')

    if not (pub_id and pub_name ):
            return 'Fill all fields!'

    cursor = mysql.connection.cursor()

    cursor.execute("SELECT * FROM publisher WHERE PID = %s", (pub_id,))
    existing_pub = cursor.fetchone()
    if existing_pub:
        cursor.close()
        return 'Publisher  already exists!'
    
    cursor.execute("INSERT INTO publisher(PID, PNAME) VALUES(%s, %s)", (pub_id, pub_name))
    mysql.connection.commit()
    cursor.close()
    return "Publisher Added Successfully!"

@app.route('/getpublishers', methods =['GET', 'POST'])
def getpublishers():
    
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM publisher")
    DBData = cursor.fetchall() 
    cursor.close()
    
    rtnames=''
    for result in DBData:
        print(result)
        rtnames+="<option value="+str(result[0])+">"+result[1]+"</option>"
    return rtnames 

@app.route('/bookshow', methods =['GET', 'POST'])
def deptshow():
    
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM book")
    row_headers=[x[0] for x in cursor.description] 
    DBData = cursor.fetchall() 
    cursor.close()
    json_data=[]
    rstr="<table border><tr>"
    for r in row_headers:
        rstr=rstr+"<th>"+r+"</th>"
    rstr=rstr+"<th>Update</th><th>Delete</th></tr>"
    cnt=0
    did=-1
    for result in DBData:
        cnt=0
        ll=['A','B','C','D','E','F','G','H','I','J','K']
        for row in result:
            if cnt==0:
                did=row
                rstr=rstr+"<td>"+str(row)+"</td>" 
            
            else:
                rstr=rstr+"<td>"+"<input type=text id="+str(ll[cnt])+str(did)+" value=\""+str(row)+"\"></td>"     
            cnt+=1
            
        rstr+="<td><a ><i class=\"fa fa-edit\" aria-hidden=\"true\" onclick=update("+str(did)+")></i></a></td>"
        rstr+="<td><a ><i class=\"fa fa-trash\" aria-hidden=\"true\" onclick=del("+str(did)+")></i></a></td>"
        
        rstr=rstr+"</tr>"
    
    rstr=rstr+"</table>"
    rstr=rstr+'''
    <script type=\"text/javascript\">
    function update(did)
    {
       title=$("#B"+did).val();
       author=$("#C"+did).val();
       price=$("#D"+did).val();
       noc=$("#E"+did).val();
       $.ajax({
        url: \"/bookupdate\",
        type: \"POST\",
        data: {did:did,title:title,author:author,price:price,noc:noc},
        success: function(data){    
        alert(data);
        loadbooks();
        }
       });
    }
   
    function del(did)
    {
    $.ajax({
        url: \"/bookdelete\",
        type: \"POST\",
        data: {did:did},
        success: function(data){
            alert(data);
            loadbooks();
        }
        });
    }
    function loadbooks(){

       $.ajax({
        url: 'http://127.0.0.1:5000/bookshow',
        type: 'POST',
        success: function(data){
          $('#viewBook').html(data);
        }
      });
    }
    
    
    </script>

'''
    return rstr


@app.route('/bookupdate', methods=['GET', 'POST'])

def bookupdate():
    isbn=request.form.get('did')
    title=request.form.get('title')
    author=request.form.get('author')
    price=request.form.get('price')
    noc=request.form.get('noc')

    if not (isbn and title and author and price and noc):
            return 'Fill all fields!'

    if int(noc) < 0:
            return "Enter the No of Books in Positive Number"
    
    cursor = mysql.connection.cursor()
    cursor.execute(''' UPDATE book SET TITTLE=%s,AUTHOR=%s,PRICE=%s,NO_OF_COPIES=%s WHERE ISBN=%s''',(title,author,price,noc,isbn))
    mysql.connection.commit()
    cursor.close()
    return "Book Updated successfully"

@app.route('/bookdelete', methods =['GET', 'POST'])
def rdelete():
    
    isbn=request.form.get('did')
    cursor = mysql.connection.cursor()
    cursor.execute(''' DELETE FROM book WHERE ISBN=%s''',(isbn,))
    mysql.connection.commit()
    cursor.close()
    return "Book Deleted successfully"

@app.route('/showpub', methods=['GET', 'POST'])
def showpub():
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM publisher")
    row_headers = [x[0] for x in cursor.description]
    DBData = cursor.fetchall()
    cursor.close()

    rstr = "<table border><tr>"
    for r in row_headers:
        rstr = rstr + "<th>" + r + "</th>"
    rstr = rstr + "<th>Update</th><th>Delete</th></tr>"

    for result in DBData:
        rstr += "<tr>"
        for i, val in enumerate(result):
            if i == 1: 
                rstr += "<td contenteditable='true' id='pname" + str(result[0]) + "' style='background-color: white; color: black;'>" + str(val) + "</td>"
            else:
                rstr += "<td>" + str(val) + "</td>"

        rstr+="<td><a ><i class=\"fa fa-edit\" aria-hidden=\"true\" onclick=updatePublisher(" + str(result[0]) + ")></i></a></td>"
        rstr+="<td><a ><i class=\"fa fa-trash\" aria-hidden=\"true\" onclick=deletePublisher(" + str(result[0]) + ")></i></a></td>"
        
        rstr=rstr+"</tr>"
    

    rstr=rstr+"</table>"
    rstr=rstr+'''
    <script type="text/javascript">
        function updatePublisher(pid) {
            var publisherName = $('#pname' + pid).text(); 
            $.ajax({
                url: '/update_publisher',
                type: 'POST',
                data: { pname: publisherName},
                success: function(data) {
                    alert(data);
                }
            });
        }

        function deletePublisher(pid) {
            if (confirm('Are you sure you want to delete this publisher?')) {
                $.ajax({
                    url: '/delete_publisher',
                    type: 'POST',
                    data: {pid: pid},
                    success: function(data) {
                        alert(data);
                    }
                });
            }
        }
        function loadpublisher(){

            $.ajax({
                url: 'http://127.0.0.1:5000/showpub',
                type: 'POST',
                success: function(data){
                $('#viewPublisher').html(data);
            }
        });
    }
    </script>
    '''

    return rstr

@app.route('/update_publisher', methods=['POST'])
def update_publisher():
    pub_id = request.form.get('pid')
    pub_name = request.form.get('pname')

    if not (pub_id and pub_name ):
        return 'Fill all fields!'

    cursor = mysql.connection.cursor()
    cursor.execute("UPDATE publisher SET PNAME = %s WHERE PID = %s", (pub_name, pub_id))
    mysql.connection.commit()
    cursor.close()
    return "Publisher Updated Successfully!"

@app.route('/delete_publisher', methods=['POST'])
def delete_publisher():
    pub_id = request.form.get('pid')

    cursor = mysql.connection.cursor()
    cursor.execute("DELETE FROM publisher WHERE PID = %s", (pub_id,))
    mysql.connection.commit()
    cursor.close()
    return "Publisher Deleted Successfully!"

@app.route('/view_books')
def view_books():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM book")
    books = cur.fetchall()
    cur.close()
    return render_template('book_manegement.html', books=books)

@app.route('/lentbookshow', methods=['GET'])
def lentbookshow():
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM lending WHERE RETURN_DATE IS  NULL")
    data = cursor.fetchall()
    cursor.close()
    
    lent_books = []
    for row in data:

        s=str(row[0]).split("-")
        dd=s[2]+"/"+s[1]+"/"+s[0]
        s=str(row[1]).split("-")
        do=s[2]+"/"+s[1]+"/"+s[0]

        lent_books.append({
            'DATE_DUE': dd ,
            'DATE_OUT': do,
            'ISBN': row[3],
            'USN': row[4]
        })

    return jsonify(lent_books)  

@app.route('/return_book', methods=['POST'])
def return_book():
    isbn = request.form.get('isbn')
    usn = request.form.get('usn')

    if not (isbn and usn ):
            return 'Fill all fields!'
    
    cur = mysql.connection.cursor()

    cur.execute("SELECT DATE_DUE FROM lending WHERE ISBN = %s AND USN = %s", (isbn, usn))
    due_date = cur.fetchone()[0]
    fine = calculate_fine(due_date)

    cur.execute("UPDATE lending SET RETURN_DATE=%s,DATE_DUE = NULL WHERE ISBN = %s AND USN = %s ", (datetime.now().date(),isbn, usn))
    mysql.connection.commit()
    cur.execute("UPDATE book SET NO_OF_COPIES = NO_OF_COPIES + 1 WHERE ISBN = %s", (isbn,))
    mysql.connection.commit()
    cur.close()

    return f'Book Returned Successfully. Fine: Rs. {fine}'

def calculate_fine(due_date):
    fine_per_day = 2
    today = datetime.now().date()

    days_difference = (today - due_date).days

    if days_difference > 0:
        fine = days_difference * fine_per_day
    else:
        fine = 0
    
    return fine 



@app.route('/getlendingusns', methods=['GET'])
def get_lending_usns():
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT USN FROM student")
    usns = cursor.fetchall()
    cursor.close()

    options = ''.join([f"<option value='{usn[0]}'>{usn[0]}</option>" for usn in usns])
    return options

@app.route('/getlendingbooks', methods=['POST'])
def get_lending_books():
    usn = request.form.get('usn')

    cursor = mysql.connection.cursor()
    cursor.execute("SELECT ISBN FROM lending WHERE USN = %s AND RETURN_DATE IS  NULL", (usn,))
    books = cursor.fetchall()
    cursor.close()

    options = ''.join([f"<option value='{book[0]}'>{book[0]}</option>" for book in books])
    return options

@app.route('/stulogin', methods=['GET', 'POST'])
def stulogin():
    if request.method == 'POST':
        usn = request.form['usn'].upper()
        pwd = request.form['pwd']

        if not (usn and pwd):
            return 'Fill all fields!'
        
        cur = mysql.connection.cursor()
        #print(usn,pwd)
        cur.execute("SELECT PASSWORD FROM student WHERE USN=%s and PASSWORD=MD5(%s)", (usn,pwd))
        result = cur.fetchone()
        
        if result:
            session['usn'] = usn  
            return render_template('/student.html')
        else:
            return "Invalid credentials!"

    return render_template('/student_login.html')

@app.route('/student', methods=['GET'])
def student():
    usn = session.get('usn')  
    if usn:
        cur = mysql.connection.cursor()
        cur.execute("SELECT ISBN, DATE_OUT, DATE_DUE,RETURN_DATE FROM lending WHERE USN=%s", (usn,))
        data = cur.fetchall()
        cur.close()
        
        lending_data = []
        for row in data:

            return_date = row[3] if row[3] else None
            date_due = row[2] if row[2] else None

            lending_data.append({
                'RETURN_DATE':str(return_date),
                'DATE_DUE': str(date_due),
                'DATE_OUT': str(row[1]),
                'ISBN': row[0]
            })
        return jsonify(lending_data)
    else:
        return "Unauthorized access"

if __name__ == '__main__':
    app.run(debug=True)
