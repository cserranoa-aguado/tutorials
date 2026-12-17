from datetime import timedelta
from odoo import api, fields, models
from odoo.exceptions import UserError

class EstateProperty(models.Model):
    _name = "estate.property"
    _description = "Estate Property"
    _order ="id desc"
    
    # Constraints
    _check_expected_price = models.Constraint(
        "CHECK(expected_price > 0)",
        "The expected price must be strictly positive",
    )
    _check_selling_price = models.Constraint(
        "CHECK(selling_price >= 0)",
        "The selling price must be positive.",
    )
    
    # Fields
    name = fields.Char(required=True)
    description = fields.Text()
    postcode = fields.Char()
    date_availability = fields.Date()
    expected_price = fields.Float(required=True)
    selling_price = fields.Float(readonly=True)
    bedrooms = fields.Integer(default="2")
    living_area = fields.Integer()
    facades = fields.Integer()
    garage = fields.Boolean()
    garden = fields.Boolean()
    garden_area = fields.Integer()
    garden_orientation = fields.Selection(
        selection=[
            ("north", "North"), 
            ("south", "South"),
            ("east", "East"),
            ("west", "West"),
                   ]
    )
    active = fields.Boolean(default="False")
    state = fields.Selection(
        selection=[
            ("new", "New"),
            ("offer_received", "Offer Received"),
            ("offer_accepted", "Offer Accepted"),
            ("sold", "Sold"),
            ("cancelled", "Cancelled"),
        ],
        required=True,
        copy=False,
        default="new",
    )

    property_type_id = fields.Many2one("estate.property.type", string="Property Type")
    buyer_id = fields.Many2one("res.partner", string="Buyer", copy=False)
    salesperson_id = fields.Many2one(
        "res.users",
        string="Salesperson",
        default=lambda self: self.env.user,
    )
    
    tag_ids = fields.Many2many("estate.property.tag", string="Tags")
    offer_ids = fields.One2many("estate.property.offer", "property_id", string="Offers")
    total_area = fields.Integer(compute="_compute_total_area",string="Total Area (sqm)")
    best_price = fields.Float(compute="_compute_best_price", string="Best Offer")
   
   
   
   
    #Methods

    @api.depends("living_area","garden_area")
    def _compute_total_area(self):
        for record in self:
            record.total_area = record.living_area + record.garden_area
            
    @api.depends("offer_ids.price")
    def _compute_best_price(self):
        for record in self:
            record.best_price = max(record.offer_ids.mapped("price"), default=0)
            
            
    @api.depends("create_date", "validity")
    def _compute_date_deadline(self):
        for record in self:
            fecha_base = record.create_date.date() if record.create_date else fields.Date.today()
            record.date_deadline = fecha_base + timedelta(days=record.validity)

    def _inverse_date_deadline(self):
        for record in self:
            fecha_base = record.create_date.date() if record.create_date else fields.Date.today()
            record.validity = (record.date_deadline - fecha_base).days
            
    @api.onchange("garden")
    def _onchange_garden(self):
            if self.garden:
                self.garden_area = 10
                self.garden_orientation = "north"
            else:
                self.garden_area = 0
                self.garden_orientation = False
        
    def action_sold(self):
            for record in self:
                if record.state == "cancelled":
                    raise UserError("A cancelled property cannot be sold.")
                record.state = "sold"
            return True 
        
    def action_cancel(self):
        for record in self:
            if record.state == "sold":
                raise UserError("A sold property cannot be cancelled.")
            record.state = "cancelled"
        return True