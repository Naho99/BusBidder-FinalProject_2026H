# Tkinter user interface. Business logic stays in backend modules.
import tkinter as tk
from tkinter import ttk,messagebox
from datetime import datetime
from uuid import uuid4
from main import load_marketplace
from src.models import Traveller
from src.booking import BookingService
from src.profiles import PROFILE_WEIGHTS
from src.metaprogramming import get_ranking_strategy
import src.ranking  # Registers the weighted ranking strategy


from database.db_manager import BookingRepository
class BookingGUI:
    def __init__(self,root):
        self.root=root;root.title('BusBidder Spain — Booking');root.geometry('1040x650')
        # Load the marketplace and connect to saved bookings.
        self.repo=BookingRepository();self.destinations,self.companies,self.offers,_=load_marketplace(self.repo)
        self.ranked=[];self.traveller=None
        form=ttk.LabelFrame(root,text='Travel preferences',padding=12);form.pack(fill='x',padx=12,pady=4)
        self.name=tk.StringVar(value='Traveller');self.destination=tk.StringVar(value='Barcelona');self.date = tk.StringVar(value='01-11-2026')
        self.budget=tk.StringVar(value='80');self.transfers=tk.StringVar(value='1');self.time=tk.StringVar(value='09:00')
        self.flex=tk.BooleanVar(value=False)

        fields = [
            ('Name', self.name),
            ('Travel date (sample: 01-11-2026)', self.date),
            ('Budget EUR', self.budget),
            ('Max transfers', self.transfers),
            ('Preferred time HH:MM', self.time)
        ]

        
        for i,(label,var) in enumerate(fields):
            ttk.Label(form,text=label).grid(row=i//3*2,column=i%3,sticky='w',padx=5)
            ttk.Entry(form,textvariable=var,width=22).grid(row=i//3*2+1,column=i%3,sticky='ew',padx=5,pady=(0,8))
        ttk.Label(form,text='Destination').grid(row=4,column=0,sticky='w')
        ttk.Combobox(form,textvariable=self.destination,values=list(self.destinations.values()),state='readonly').grid(row=5,column=0,sticky='ew')
        ttk.Checkbutton(form,text='Flexible ticket required',variable=self.flex).grid(row=5,column=1,sticky='w')
        # Profiles provide fixed, explainable weights while keeping the GUI simple.
        # Each profile uses four weights that add up to 1.0 (100%).
        self.profile_weights = PROFILE_WEIGHTS
        self.profile = tk.StringVar(value='Budget Traveler')
        self.custom_weights = {
        'price': tk.StringVar(value='0.25'),
        'duration': tk.StringVar(value='0.25'),
        'time': tk.StringVar(value='0.25'),
        'flexibility': tk.StringVar(value='0.25')
        }
        profile_frame = ttk.LabelFrame(root, text='Traveler type', padding=8)
        profile_frame.pack(fill='x', padx=12)

    
        selection_frame = ttk.Frame(profile_frame)
        selection_frame.grid(row=0, column=0, columnspan=3, sticky='w')

        ttk.Label(
            selection_frame,
            text='Choose what matters most:'
        ).pack(side='left', padx=5)

        ttk.Combobox(
            selection_frame,
            textvariable=self.profile,
            values=list(self.profile_weights) + ['Custom'],
            state='readonly',
            width=22
        ).pack(side='left', padx=5)
        ttk.Button(profile_frame, text='Search & Rank', command=self.search).grid(row=4, column=0, columnspan=2, sticky='w', padx=5, pady=8)
        self.profile_description = tk.StringVar()
        ttk.Label(profile_frame, textvariable=self.profile_description).grid(row=1, column=0, columnspan=3, sticky='w', padx=5, pady=(6, 0))
        self.profile.trace_add('write', self.update_profile_description)
        self.update_profile_description()
        ttk.Label(
            profile_frame,
            text="To set your own preferences, select 'Custom' above and enter the weights you prefer below (total must equal 1.0):"
        ).grid(row=2, column=0, sticky='w', padx=5, pady=5)

        weights_frame = ttk.Frame(profile_frame)
        weights_frame.grid(row=3, column=0, columnspan=3, sticky='w')

        for col, (criterion, variable) in enumerate(self.custom_weights.items()):
            ttk.Label(weights_frame, text=criterion.title()).grid(
            row=0, column=col, padx=5
            )
            ttk.Entry(weights_frame, textvariable=variable, width=12).grid(
                row=1, column=col, padx=5
            )
        columns=('offer','company','departure','price','duration','transfers','flexibility','seats','score')
        self.tree=ttk.Treeview(root,columns=columns,show='headings',height=5)
        for c in columns:self.tree.heading(c,text=c.title());self.tree.column(c,width=100,anchor='center')
        self.tree.pack(fill='both',expand=True,padx=12,pady=8)
        self.tree.bind('<<TreeviewSelect>>', self.show_score_breakdown)


        # Bottom section: explanations on the left, booking button on the right
        bottom_frame = ttk.Frame(root)
        bottom_frame.pack(side='bottom', fill='x', padx=12, pady=3)

        text_frame = ttk.Frame(bottom_frame)
        text_frame.pack(side='left', fill='x', expand=True)

        self.explanation = tk.StringVar(
            value='Search for offers to view rankings and select a booking.'
        )

        ttk.Label(
            text_frame,
            textvariable=self.explanation,
            wraplength=650
        ).pack(anchor='w', pady=2)

        self.score_details = tk.StringVar(
            value='Select an offer to see its scores.'
        )

        ttk.Label(
            text_frame,
            textvariable=self.score_details,
            wraplength=650
        ).pack(anchor='w', pady=4)

        ttk.Button(
            bottom_frame,
            text='Confirm selected booking',
            command=self.book
        ).pack(side='right', padx=10, pady=8)

        
    def update_profile_description(self, *_):
        """Updates the description displayed for the selected traveller profile."""
        descriptions = {
            'Budget Traveler': 'Prioritizes affordable tickets.',
            'Business Traveler': 'Prioritizes shorter journeys and convenient departures.',
            'Flexible Traveler': 'Prioritizes flexible ticket conditions.',
        }
        self.profile_description.set(descriptions.get(self.profile.get(), ''))

    # Apply the selected preferences and show the best eligible offers.
    def search(self):
            """Validate user inputs, rank eligible offers, and display the results."""
            try:
                # Validate name
                if not self.name.get().strip():
                    raise ValueError("Please enter your name.")
    
                # Validate budget
                if not self.budget.get().strip():
                    raise ValueError("Please enter a budget in EUR.")
                
                # Validate time
                if not self.time.get().strip():
                    raise ValueError("Please enter a preferred departure time (HH:MM).")
    
                # Get ranking weights
                if self.profile.get() == 'Custom':
                    if any(
                        not variable.get().strip()
                        for variable in self.custom_weights.values()
                    ):
                        raise ValueError("Please fill in all four ranking weights.")
    
                    weights = {
                        key: float(variable.get())
                        for key, variable in self.custom_weights.items()
                    }
    
                    if any(value < 0 or value > 1 for value in weights.values()):
                        raise ValueError("Each weight must be between 0 and 1.")
    
                    if abs(sum(weights.values()) - 1.0) > 0.000001:
                        raise ValueError("The weights must add up to 1.0.")
                else:
                    weights = self.profile_weights[self.profile.get()].copy()
    
                destination = next(
                    k for k, v in self.destinations.items()
                    if v == self.destination.get()
                )
    
                travel_date = self.date.get()
    
                self.traveller = Traveller(
                    'TRV-' + uuid4().hex[:12].upper(),
                    self.name.get().strip(),
                    destination,
                    float(self.budget.get()),
                    self.transfers.get(),
                    self.time.get(),
                    weights,
                    travel_date,
                    self.flex.get()
                )
    
                # Read current seats from the database
                for o in self.offers:
                    o.available_seats = self.repo.remaining(o.offer_id)
    
                self.ranked = get_ranking_strategy("weighted")(
                    self.offers, self.traveller
                )
    
                # Clear previous results
                for row in self.tree.get_children():
                    self.tree.delete(row)
    
                self.score_details.set(
                    "Select an offer to see its scores."
                )
    
                # Display ranked offers
                for s in self.ranked:
                    o = s.offer
    
                    self.tree.insert(
                        '', 'end',
                        iid=o.offer_id,
                        values=(
                            o.offer_id,
                            self.companies[o.company_id].name,
                            o.departure_time,
                            f'€{o.price_eur:.2f}',
                            f'{o.duration_hours}h',
                            o.transfers,
                            o.flexibility_score,
                            o.available_seats,
                            s.total_score
                        )
                    )
    
                # Show explanation or no-results message
                if not self.ranked:
                    self.explanation.set(
                        "No eligible offers. Adjust your budget or preferences."
                    )
                    messagebox.showinfo(
                        "No offers found",
                        "No bus offers match your selected budget and preferences."
                    )
                else:
                    self.explanation.set(
                        BookingService.generate_explanation(
                            self.ranked[0],
                            self.companies[self.ranked[0].offer.company_id].name
                        )
                    )
    
            except Exception as e:
                messagebox.showerror("Invalid request", str(e))
        # Save the selected booking, then refresh the displayed seat count.

    def show_score_breakdown(self, event=None):
        """Displays the individual criterion scores for the selected bus offer."""
        selected = self.tree.selection()

        if not selected:
            return

        scored_offer = next(
        (s for s in self.ranked if s.offer.offer_id == selected[0]),
        None
        )

        if scored_offer is None:
            return

        scores = scored_offer.score_breakdown

        self.score_details.set(
            f"Price: {scores['price_score']:.2f} | "
            f"Duration: {scores['duration_score']:.2f} | "
            f"Time: {scores['time_score']:.2f} | "
            f"Flexibility: {scores['flexibility_score']:.2f} | "
            f"Total: {scored_offer.total_score:.2f}"
        )
    def book(self):
        """Confirms the selected offer, create a booking, and refresh availability."""
        selected=self.tree.selection()

        if not selected or not self.traveller:
            messagebox.showwarning(
                "Select an offer",
                "Search and select an offer first."
            )
            return

        offer=next(s.offer for s in self.ranked if s.offer.offer_id==selected[0]);company=self.companies[offer.company_id]
        if not messagebox.askyesno('Confirm booking',f'Book {offer.offer_id} for €{offer.price_eur:.2f}?'):return
        try:
            booking=BookingService.create_booking(self.traveller,offer,company.cancellation_policy,self.repo)
            messagebox.showinfo(
               "Booking confirmed",
               f"Reference: {booking.booking_reference}\n"
               f"Offer: {booking.offer_id}\n"
               f"Cancellation policy: {booking.cancellation_policy}\n"
               f"Price: €{booking.final_price_eur:.2f}"
           )
            # Refresh the table so the new seat count is visible.
            self.search()
        except Exception as e:messagebox.showerror('Booking failed',str(e))
def launch():
    """Creates the Tkinter application window and start its event loop."""
    root=tk.Tk();BookingGUI(root);root.mainloop()
