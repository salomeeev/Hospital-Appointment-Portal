// AJAX schedule slot loader and selection coordinator

document.addEventListener('DOMContentLoaded', function() {
    const doctorSelect = document.getElementById('id_doctor');
    const dateInput = document.getElementById('id_appointment_date');
    const hiddenSlotSelect = document.getElementById('id_time_slot');
    const slotsAlert = document.getElementById('slots-alert');
    const slotsGrid = document.getElementById('slots-btn-grid');
    const workingDaysInfo = document.getElementById('doctor-working-days-info');

    // Attach event listeners to input changes
    if (doctorSelect && dateInput) {
        doctorSelect.addEventListener('change', fetchSlots);
        dateInput.addEventListener('change', fetchSlots);
    }

    // Call once on startup if fields are pre-populated (e.g. redirected with doctor_id)
    if (doctorSelect && doctorSelect.value && dateInput && dateInput.value) {
        fetchSlots();
    }

    function fetchSlots() {
        const doctorId = doctorSelect.value;
        const dateVal = dateInput.value;

        // Reset display state if values are missing
        if (!doctorId || !dateVal) {
            slotsGrid.classList.add('d-none');
            slotsGrid.innerHTML = '';
            slotsAlert.classList.remove('d-none');
            slotsAlert.innerHTML = '<i class="fa-solid fa-circle-info me-2"></i> Please select a doctor and date above to load available consulting hours.';
            workingDaysInfo.textContent = '';
            hiddenSlotSelect.value = '';
            return;
        }

        // Display Loading state
        slotsAlert.classList.remove('d-none');
        slotsAlert.innerHTML = '<i class="fa-solid fa-spinner fa-spin me-2"></i> Querying real-time slot bookings, please wait...';
        slotsGrid.classList.add('d-none');

        const apiUrl = `/get-slots/?doctor_id=${doctorId}&date=${dateVal}`;

        fetch(apiUrl)
            .then(response => {
                if (!response.ok) {
                    throw new Error('Failed to retrieve slot schedule.');
                }
                return response.json();
            })
            .then(data => {
                // Display doctor schedule info
                workingDaysInfo.innerHTML = `<i class="fa-solid fa-calendar-week me-1"></i> Available days: <strong class="text-teal">${data.available_days}</strong>`;

                // Check if doctor has working days matches the weekday selected
                const chosenDate = new Date(dateVal);
                // Get weekday name, e.g. "Monday" (Note: date is parsed in UTC/local depending on ISO string, let's parse safely)
                // Use ISO components to avoid timezone offset shifts:
                const year = parseInt(dateVal.substring(0, 4));
                const month = parseInt(dateVal.substring(5, 7)) - 1;
                const day = parseInt(dateVal.substring(8, 10));
                const localDate = new Date(year, month, day);
                const weekdayName = localDate.toLocaleDateString('en-US', { weekday: 'long' });

                const docDaysList = data.available_days.split(',').map(d => d.trim().toLowerCase());
                const isWorkingDay = docDaysList.some(day => day === weekdayName.toLowerCase());

                if (!isWorkingDay) {
                    slotsAlert.classList.remove('d-none');
                    slotsAlert.className = 'alert alert-danger py-3 border-0 rounded-3 small';
                    slotsAlert.innerHTML = `<i class="fa-solid fa-triangle-exclamation me-2"></i> Dr. Selected is not scheduled to work on <strong>${weekdayName}s</strong>. Working schedule: ${data.available_days}`;
                    slotsGrid.classList.add('d-none');
                    hiddenSlotSelect.value = '';
                    return;
                }

                // Render Slot buttons
                slotsAlert.classList.add('d-none');
                slotsGrid.classList.remove('d-none');
                slotsGrid.innerHTML = '';

                const bookedSlots = data.booked_slots || [];
                const allSlots = data.all_slots || [];

                allSlots.forEach(slot => {
                    const btn = document.createElement('div');
                    btn.className = 'slot-btn';
                    btn.textContent = slot;

                    const isBooked = bookedSlots.includes(slot);

                    if (isBooked) {
                        btn.classList.add('disabled');
                    } else {
                        // Click Handler to select slot
                        btn.addEventListener('click', function() {
                            // Clear selections
                            document.querySelectorAll('.slot-btn').forEach(b => b.classList.remove('selected'));
                            // Set selection class
                            this.classList.add('selected');
                            // Write to hidden select element
                            hiddenSlotSelect.value = slot;
                        });
                        
                        // Keep selected state if form was previously loaded with this selection
                        if (hiddenSlotSelect.value === slot) {
                            btn.classList.add('selected');
                        }
                    }

                    slotsGrid.appendChild(btn);
                });
            })
            .catch(error => {
                slotsAlert.classList.remove('d-none');
                slotsAlert.className = 'alert alert-danger py-3 border-0 rounded-3 small';
                slotsAlert.innerHTML = `<i class="fa-solid fa-circle-exclamation me-2"></i> Error: ${error.message}`;
            });
    }
});
