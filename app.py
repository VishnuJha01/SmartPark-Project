from flask import Flask, render_template, redirect, url_for, request
from datetime import datetime
from model import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///parking.db'
db.init_app(app)

# ---------------------- SMARTPARK HOME ----------------------
@app.route('/')
def base():
    return render_template('base.html')

# ---------------------- LOGIN ----------------------
@app.route('/smartpark/login', methods=['GET', 'POST'])
def smartpark():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('pswd')
        user = User.query.filter_by(email=email).first()

        if user and user.password == password and user.email == 'Vishnu@parking.com':
            return redirect(url_for("admin_summary"))
        
        elif user and user.password == password:
            return redirect(url_for("user_dashboard", user_id=user.id))

        else:
            return render_template('message.html', type = 'danger', message = 'No User Found!')
    return render_template('login.html')

# ---------------------- USER REGISTRATION ----------------------
@app.route("/smartpark/register", methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template('register.html')
    else:
        email = request.form.get('email')
        password = request.form.get('pswd')
        fullname = request.form.get('fullname')
        address = request.form.get('address')
        pincode = request.form.get('pincode')

        user = User.query.filter_by(email=email).first()
        
        if user:
            return render_template('message.html', type='danger', message='User already exists')
        else:
            new_user = User(email=email, password=password, address=address, pin_code=pincode, full_name=fullname)
            db.session.add(new_user)
            db.session.commit()
            return render_template('message.html', type='success', message='User registered successfully! Go Back & Login')


# ---------------------- ADMIN Parking Lot ----------------------

@app.route("/admin/dashboard/parking_lot")
def parking_lot():
    lots = ParkingLot.query.all()
    return render_template("parking_lot.html", name = "Vishnu Jha", lots = lots)


# ---------------------- ADMIN Adding Parking Lot ----------------------
@app.route("/addlot", methods=['GET', 'POST'])
def add_lot():
    if request.method == 'POST':
        name = request.form.get('name')
        address = request.form.get('address')
        pincode = request.form.get('pincode')
        price = request.form.get('price')
        total_spots = int(request.form.get('total_spots'))
        id = request.form.get('id')
        parking_lot = ParkingLot.query.filter_by(id=id).first()
        if parking_lot:
            return render_template('message.html', type='danger', message='Parking Lot already exists')
        else:
            new_parking_lot = ParkingLot(id = id, name = name, price = price, address = address, pin_code = pincode, total_spots = total_spots)
            db.session.add(new_parking_lot)
            db.session.commit()

            for i in range(total_spots):
                spot = ParkingSpot(lot_id=new_parking_lot.id, status='A')
                db.session.add(spot)

            db.session.commit()
            return redirect(url_for("parking_lot"))
    return render_template('addlot.html')

# ---------------------- ADMIN Edit Lot ----------------------
@app.route("/editlot/<int:id>", methods=['GET', 'POST'])
def edit_lot(id):
    lot = ParkingLot.query.get(id)

    if not lot:
        return render_template('message.html', type='danger', message='Parking Lot not found.')

    occupied_spot = ParkingSpot.query.filter_by(lot_id = lot.id, status='O').first()

    if occupied_spot:
        return render_template('message.html', type='danger', message='Cannot edit! Some spots are Occupied.')
    
    if request.method == 'POST':
        lot.name = request.form.get('name')
        lot.price = request.form.get('price')
        lot.address = request.form.get('address')
        lot.pin_code = request.form.get('pincode')

        new_spots = int(request.form.get('total_spots'))
        current_spots = len(lot.spots)

        if new_spots > current_spots:
            for i in range(new_spots - current_spots):
                new_spot = ParkingSpot(lot_id=lot.id, status='A')
                db.session.add(new_spot)
        elif new_spots < current_spots:
            remove_spots = ParkingSpot.query.filter_by(lot_id=lot.id, status='A').limit(current_spots - new_spots).all()
            for spot in remove_spots:
                db.session.delete(spot)

        lot.total_spots = new_spots
        db.session.commit()
        return redirect(url_for("parking_lot"))

    return render_template('editlot.html', lot=lot)

# ---------------------- ADMIN Delete Lot ----------------------

@app.route("/deletelot/<int:id>", methods = ['POST'])
def delete_lot(id):
    lot = ParkingLot.query.get(id)

    if not lot:
        return render_template('message.html', type='danger', message='Parking Lot not found.')

    occupied_spots = ParkingSpot.query.filter_by(lot_id=lot.id, status='O').count()
    if occupied_spots > 0:
        return render_template('message.html', type='danger', message='Cannot delete. Some spots are occupied.')
    
    ParkingSpot.query.filter_by(lot_id=lot.id).delete()
    db.session.delete(lot)
    db.session.commit()

    return redirect(url_for("parking_lot"))

# ---------------------- ADMIN's Profile ----------------------
@app.route('/admin/profile')
def admin_profile():
    admin = User.query.filter_by(email='Vishnu@parking.com').first()
    return render_template('admin_profile.html', admin=admin)


# ---------------------- ADMIN Profile Edit ----------------------
@app.route('/admin/profile/edit', methods = ['GET', 'POST'])
def edit_profile():
    admin = User.query.filter_by(email='Vishnu@parking.com').first()

    if request.method == 'POST':
        admin.full_name = request.form.get('full_name')
        admin.address = request.form.get('address')
        admin.pin_code = request.form.get('pin_code')
        db.session.commit()
        return redirect(url_for('admin_profile'))
    return render_template('edit_admin_profile.html', admin=admin)

# ---------------------- ADMIN View Spots ----------------------
@app.route('/admin/dashboard/parking_lot/<int:id>/view')
def view_spot(id):
    spot = ParkingSpot.query.get(id)
    user_res = None
    if spot.status == 'O':
        user_res = Reservation.query.filter_by(spot_id=spot.id).order_by(Reservation.parking_timestamp.desc()).first()
    return render_template('view_spot.html', spot=spot, user_res=user_res)

# ---------------------- Admin Can View Registered Users ----------------------
@app.route('/admin/dashboard/users')
def view_users():
    users = User.query.filter_by(is_admin=False).all()
    return render_template('admin_view_user.html', users=users)


# ---------------------- Admin View User Details ----------------------
@app.route('/admin/dashboard/user/<int:user_id>/details')
def user_details(user_id):
    user = User.query.get(user_id)
    res = Reservation.query.filter_by(user_id=user_id).all()
    return render_template('admin_user_details.html', user=user, res=res)

# ---------------------- Admin Home + Summary ----------------------
@app.route('/admin/dashboard')
def admin_summary():
    total_lots = ParkingLot.query.all()
    total_spots = ParkingSpot.query.all()
    available_spots = ParkingSpot.query.filter_by(status='A').all()
    occupied_spots = ParkingSpot.query.filter_by(status='O').all()

    available_count = len(available_spots)
    occupied_count = len(occupied_spots)

    fig1, ax1 = plt.subplots(figsize=(5, 3.5))
    if available_count + occupied_count == 0:
        ax1.text(0.5, 0.5, 'No Data', ha='center', va='center', fontsize=14)
        ax1.axis('off')
    else:
        ax1.pie(
            [available_count, occupied_count],
            labels=['Available', 'Occupied'],
            colors=['#2196F3', '#F44336'],
            autopct='%1.1f%%',
            startangle=90
        )


    fig1.savefig("static/image/spot_availability_pie.png")
    plt.close(fig1)


    lot_names = [lot.name for lot in total_lots]
    spot_counts = [len(lot.spots) for lot in total_lots]

    fig2, ax2 = plt.subplots(figsize=(5, 3.5))
    if not spot_counts:
        ax2.text(0.5, 0.5, 'No Lots Available', ha='center', va='center', fontsize=14)
        ax2.axis('off')
    else:
        ax2.bar(lot_names, spot_counts, color='#2196F3')
        ax2.set_xlabel('Parking Lot')
        ax2.set_ylabel('Number of Spots')

    fig2.tight_layout()
    fig2.savefig("static/image/spots_per_lot_bar.png")
    plt.close(fig2)

    return render_template('admin_dashboard.html',
        total_lots=total_lots,
        total_spots=total_spots,
        available_spots=available_spots,
        occupied_spots=occupied_spots,
        pie_chart_url=url_for('static', filename='image/spot_availability_pie.png'),
        bar_chart_url=url_for('static', filename='image/spots_per_lot_bar.png'),
    )


# ---------------------- User Dashboard ----------------------
@app.route("/user/dashboard/<int:user_id>")
def user_dashboard(user_id):
    lots = ParkingLot.query.all()
    user = User.query.get(user_id)
    reservations = Reservation.query.filter_by(user_id=user_id).order_by(Reservation.parking_timestamp.desc()).all()
    return render_template("user_dashboard.html", lots=lots, user=user, user_id=user.id, reservations=reservations)


# ---------------------- User Profile ------------------------
@app.route('/user/dashboard/profile/<int:user_id>')
def user_profile(user_id):
    user = User.query.get(user_id)
    return render_template('user_profile.html', user=user)


# ---------------------- User Booking ------------------------
@app.route("/user/dashboard/booking", methods = ['GET', 'POST'])
def book():
    lot_id = request.args.get('lot_id', type=int)
    user_id = request.args.get('user_id', type=int)
    user = User.query.get(user_id)
    spot = ParkingSpot.query.filter_by(lot_id=lot_id, status='A').first()

    if request.method == 'POST':
        vehicle_number = request.form.get('vehicle_number').upper()

        exist_book = Reservation.query.filter_by(vehicle_number=vehicle_number,leaving_timestamp=None).first()

        if exist_book:
            return render_template('message.html', type='danger', message='This vehicle is already parked!')
        
        spot.status = 'O'

        lot = ParkingLot.query.get(lot_id)
        if lot.total_spots > 0:
            lot.total_spots -= 1

        reservation = Reservation(user_id=user_id,spot_id=spot.id,vehicle_number=vehicle_number,parking_timestamp=datetime.now())
        db.session.add(reservation)
        db.session.commit()
        return render_template('message.html', type='success', message='Booking Successfully Done!')

    return render_template('booking.html', lot_id=lot_id, user_id=user_id, spot_id=spot.id, user=user)


# ---------------------- User Parking Releasing ------------------------
@app.route("/user/dashboard/release/<int:reservation_id>", methods = ['GET', 'POST'])
def release_spot(reservation_id):
    res = Reservation.query.get(reservation_id)

    if res.leaving_timestamp is not None:
        return render_template('message.html', type='info', message='The spot has already been vacated.')
    
    user = res.user
    spot = res.spot
    lot = spot.lot

    if request.method == 'POST':
        res.leaving_timestamp = datetime.now()
        res.parking_cost = lot.price

        spot.status = 'A'

        db.session.commit()
        return render_template('message.html', type='success', message='Payment done! Thanks for parking.')
    
    curr_time = datetime.now()
    est_cost = lot.price

    return render_template('release_spot.html',res=res, user=user, curr_time=curr_time,
        est_cost=est_cost)

# ---------------------- User Summary ----------------------
@app.route('/user/dashboard/summary/<int:user_id>')
def user_summary(user_id):
    user = User.query.get(user_id)
    reservations = Reservation.query.filter_by(user_id=user_id).all()

    if not reservations:
        return render_template('message.html', type='info', message='No reservation data available.')
    
    lot_counts = {}
    for res in reservations:
        if res.spot and res.spot.lot:
            lot_name = res.spot.lot.name
            lot_counts[lot_name] = lot_counts.get(lot_name, 0) + 1
        else:
            lot_counts['[Deleted Lot]'] = lot_counts.get('[Deleted Lot]', 0) + 1

    fig1, ax1 = plt.subplots(figsize=(5, 3.5))
    ax1.bar(lot_counts.keys(), lot_counts.values(), color='cornflowerblue')
    ax1.set_title("Bookings per Parking Lot")
    ax1.set_ylabel("Bookings")
    fig1.savefig("static/image/plot_bookings.png")
    plt.close(fig1)

    costs = [res.parking_cost for res in reservations if res.parking_cost is not None]

    if costs:
        fig2, ax2 = plt.subplots(figsize=(5, 3.5))
        ax2.hist(costs, bins=10, color='salmon')
        ax2.set_title("Parking Cost Distribution")
        ax2.set_xlabel("Cost (₹)")
        ax2.set_ylabel("Frequency")
        fig2.tight_layout()
        fig2.savefig("static/image/plot_costs.png")
        plt.close(fig2)
    else:
        fig2, ax2 = plt.subplots(figsize=(5, 3.5))
        ax2.text(0.5, 0.5, 'No cost data', ha='center', va='center', fontsize=14)
        ax2.axis('off')
        fig2.savefig("static/image/plot_costs.png")
        plt.close(fig2)

    return render_template("user_summary.html", user=user)

# ---------------------- ADMIN CREATION ----------------------
def create_admin():
    if not User.query.filter_by(email='Vishnu@parking.com').first():
        admin = User(
            email='Vishnu@parking.com',
            password='123',
            full_name='Vishnu Kumar Jha',
            address='Admin HeadQuarter',
            pin_code='846002',
            is_admin=True
        )
        db.session.add(admin)
        db.session.commit()

# ---------------------- RUN ----------------------

with app.app_context():
    db.create_all()
    create_admin()

if __name__ == '__main__':
    app.run(debug=True)