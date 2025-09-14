const API_URL = '/bookings';

let editMode = false; // Flag to indicate if the form is in edit mode
let editBookingId = null; // Store the ID of the booking being edited

async function fetchBookings() {
    try {
        const response = await fetch(API_URL);
        const bookings = await response.json();
        console.log("Fetched bookings:", bookings); // Debug log

        if (!response.ok) {
            console.error("Error fetching bookings:", bookings);
            alert(`Failed to fetch bookings: ${bookings.error || "Unknown error"}`);
            return;
        }

        renderBookings(bookings);
    } catch (error) {
        console.error("Error fetching bookings:", error);
        alert("An error occurred while fetching bookings.");
    }
}

async function editBooking(id) {
    try {
        const response = await fetch(`${API_URL}/${id}`);
        if (!response.ok) {
            const error = await response.json();
            console.error("Error fetching booking:", error);
            alert("Failed to fetch booking details. Please try again.");
            return;
        }

        const booking = await response.json();
        document.getElementById('name').value = booking.name;
        document.getElementById('phone').value = booking.phone;
        document.getElementById('checkin').value = booking.checkin;
        document.getElementById('checkout').value = booking.checkout;

        editMode = true; // Set edit mode to true
        editBookingId = id; // Store the ID of the booking being edited
        console.log(`Editing booking with ID: ${id}`); // Debug log
    } catch (error) {
        console.error("Error:", error);
        alert("An error occurred while fetching the booking details.");
    }
}

async function deleteBooking(id) {
    try {
        const response = await fetch(`${API_URL}/${id}`, { method: 'DELETE' });

        if (!response.ok) {
            const error = await response.json();
            console.error("Error deleting booking:", error);
            alert("Failed to delete booking. Please try again.");
            return;
        }

        console.log("Booking deleted successfully");
        fetchBookings(); // Refresh the bookings table
    } catch (error) {
        console.error("Error:", error);
        alert("An error occurred while deleting the booking.");
    }
}

document.getElementById('bookingForm').addEventListener('submit', async function (e) {
    e.preventDefault(); // Prevent default form submission

    const name = document.getElementById('name').value.trim();
    const phone = document.getElementById('phone').value.trim();
    const checkin = document.getElementById('checkin').value;
    const checkout = document.getElementById('checkout').value;

    if (!/^\d{10}$/.test(phone)) {
        alert('Phone number must be exactly 10 digits.');
        return;
    }

    if (new Date(checkout) <= new Date(checkin)) {
        alert('Check-out date must be after check-in date.');
        return;
    }

    const bookingData = { name, phone, checkin, checkout };

    try {
        if (editMode) {
            // Update existing booking
            console.log(`Updating booking with ID: ${editBookingId}`); // Debug log
            const response = await fetch(`${API_URL}/${editBookingId}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(bookingData)
            });

            const responseData = await response.json();
            console.log("Response from backend (update):", responseData); // Debug log

            if (!response.ok) {
                console.error("Error updating booking:", responseData);
                alert(`Failed to update booking: ${responseData.error || "Unknown error"}`);
                return;
            }

            alert("Booking updated successfully.");
            editMode = false; // Reset edit mode
            editBookingId = null; // Clear the booking ID
        } else {
            // Add new booking
            console.log("Adding new booking:", bookingData); // Debug log
            const response = await fetch(API_URL, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(bookingData)
            });

            const responseData = await response.json();
            console.log("Response from backend (add):", responseData); // Debug log

            if (!response.ok) {
                console.error("Error adding booking:", responseData);
                alert(`Failed to add booking: ${responseData.error || "Unknown error"}`);
                return;
            }

            alert("Booking added successfully.");
        }

        document.getElementById('bookingForm').reset(); // Clear the form
        fetchBookings(); // Refresh the bookings table
    } catch (error) {
        console.error("Error submitting form:", error);
        alert("An error occurred while submitting the form.");
    }
});

function renderBookings(bookings) {
    const table = document.getElementById('bookingTable');
    const tbody = table.querySelector('tbody');
    tbody.innerHTML = ''; // Clear existing bookings

    bookings.forEach(booking => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${booking.id}</td>
            <td>${booking.name}</td>
            <td>${booking.phone}</td>
            <td>${booking.checkin}</td>
            <td>${booking.checkout}</td>
            <td>
                <button class="btn edit-btn" onclick="editBooking(${booking.id})">Edit</button>
                <button class="btn delete-btn" onclick="deleteBooking(${booking.id})">Delete</button>
            </td>
        `;
        tbody.appendChild(row);
    });

    table.style.display = bookings.length > 0 ? 'table' : 'none';
}

document.addEventListener('DOMContentLoaded', fetchBookings);
