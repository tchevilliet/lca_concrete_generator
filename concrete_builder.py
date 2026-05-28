import bw2data as bd
import bw2io as bi
import bw2calc as bc
from datetime import datetime


# ENVIRONMENT DETECTION

def is_jupyter():
    """Detect if code is running in Jupyter notebook"""
    try:
        from IPython import get_ipython
        if get_ipython() is None:
            return False
        if 'IPKernelApp' in get_ipython().config:
            return True
        return False
    except:
        return False

IS_JUPYTER = is_jupyter()

if IS_JUPYTER:
    import ipywidgets as widgets
    from IPython.display import display, clear_output
else:
    import questionary

PROD_PROCESSES = {
    "cement" : {
        "CEM_I" : {"name" : "market for cement, Portland" ,
        "location" : "Europe without Switzerland"},
        "CEM_II/A" : {"name" : "market for cement, CEM II/A" ,
        "location" : "Europe without Switzerland"},
        "CEM_II/B" : {"name" : "market for cement, CEM II/B" ,
        "location" : "Europe without Switzerland"},
        "CEM_III/A" : {"name" : "market for cement, CEM III/A" ,
        "location" : "Europe without Switzerland"},
        "CEM_III/B" : {"name" : "market for cement, CEM III/B" ,
        "location" : "Europe without Switzerland"},
        "CEM_III/C" : {"name" : "market for cement, CEM III/C" ,
        "location" : "Europe without Switzerland"},
        "CEM_IV/A" : {"name" : "market for cement, CEM IV/A" ,
        "location" : "Europe without Switzerland"},
        "CEM_IV/B" : {"name" : "market for cement, CEM IV/B" ,
        "location" : "Europe without Switzerland"},
        "CEM_V/A" : {"name" : "market for cement, CEM V/A" ,
        "location" : "Europe without Switzerland"},
        "CEM_V/B" : {"name" : "market for cement, CEM V/B" ,
        "location" : "Europe without Switzerland"}
    },
    "sand" : {
        "sand" : {"name" : "market for sand", "location" : "RoW"}
    },
    "gravel" : {
        "gravel_crushed" : {"name" : "market for gravel, crushed",
        "location" : "RoW"}
    },
    "water" : {
        "FR_tap_water" : {"name" : "market for tap water",
        "location" : "Europe without Switzerland"}
    },
    "diesel" : {
        "diesel_burned_in_building_machine" : {
            "name" : "market for diesel, burned in building machine",
            "location" : "GLO"
        }
    },
    "electricity" : {
        "FR_electricity_medium_voltage" : {
            "name" : "market for electricity, medium voltage",
            "location" : "FR"
        }
    },
    "plastifier" : {
        "chemicals_organic" :{
            "name" : "market for chemical, organic",
            "location" : "GLO"
        }
    }
}

DEFAULT_AMOUNTS = {
    "cement" : 350,
    "sand" : 800,
    "gravel" : 1100,
    "water" : 175,
    "diesel" : 5.01,
    "electricity" : 2.99,
    "plastifier" : 2.24
}

####################################################### Class definition

class ConcreteBuilder:
    """
    Interactive Concrete Configurator class.
    """
    
    def __init__(self, force_jupyter=None):
        """
        Initialize builder
        
        Parameters:
        -----------
        force_jupyter : bool, optional
            Override environment detection. True for Jupyter mode, False for CLI mode.
            If None, auto-detect environment.
        """
        self.is_jupyter = force_jupyter if force_jupyter is not None else IS_JUPYTER
        self.project = None
        self.techno_db = None
        self.concrete_db = None
        self.ingredients = None
        self.recipe = {}
        
        print(f"Running in {'Jupyter' if self.is_jupyter else 'CLI'} mode")
    
    # PROJECT SELECTION
    
    def select_project(self):
        """
        Select Brightway project.
        """
        if self.is_jupyter:
            self._select_project_jupyter()
        else:
            self._select_project_cli()
    
    def _select_project_jupyter(self):
        """
        Jupyter version of select_project
        """
        project_names = [p.name for p in bd.projects]
        
        dropdown = widgets.Dropdown(
        options=project_names,
        description='Project:',
        style={'description_width': 'initial'}
        )
        
        output = widgets.Output()
        
        def on_change(change):
            if change['type'] == 'change' and change['name'] == 'value':
                with output:
                    clear_output()
                    bd.projects.set_current(change['new'])
                    self.project = change['new']
                    print(f"Project set to: {change['new']}")
        
        dropdown.observe(on_change)
        
        display(widgets.VBox([
            widgets.Label('Select Brightway Project'),
            dropdown,
            output
        ]))
    
    def _select_project_cli(self):
        """
        CLI version of select_project
        
        """
        projet = questionary.select(
            "Select Brightway Project",
            choices=[p.name for p in bd.projects],
            use_arrow_keys=True,
            qmark="?",
            pointer=">"
        ).ask()
        bd.projects.set_current(projet)
        self.project = projet
        print(f"Project set to: {projet}")
    
    # TECHNOSPHERE SELECTION
    
    def select_technosphere(self):
        """
        Select technosphere database.

        """
        if self.is_jupyter:
            self._select_technosphere_jupyter()
        else:
            self._select_technosphere_cli()
    
    def _select_technosphere_jupyter(self):
        """
        Jupyter version of select_technosphere

        """
        db_names = list(bd.databases)
        
        dropdown = widgets.Dropdown(
            options=db_names,
            description='Technosphere:',
            style={'description_width': 'initial'}
        )

        output = widgets.Output()
        
        def on_change(change):
            if change['type'] == 'change' and change['name'] == 'value':
                with output:
                    clear_output()
                    self.techno_db = bd.Database(dropdown.value)
                    print(f"Technosphere database: {dropdown.value}")
        
        dropdown.observe(on_change)

        display(widgets.VBox([
            widgets.Label('Select Technosphere Database'),
            dropdown,
            output
        ]))

    def _select_technosphere_cli(self):
        """
        CLI version of select_technosphere
        
        """
        techno_db_name = questionary.select(
            "Select Technosphere Database ", 
            choices=list(bd.databases),
            use_arrow_keys=True,
            qmark="?",
            pointer=">"
        ).ask()
        self.techno_db = bd.Database(techno_db_name)
        print(f"Technosphere database: {techno_db_name}")

    # CONCRETE DATABASE CREATION
    
    def create_concrete_database(self, name=None):
        """
        Create concrete database
        
        """
        if self.is_jupyter:
            self._create_concrete_database_jupyter(name)
        else:
            self._create_concrete_database_cli(name)

    
    def _create_concrete_database_jupyter(self, name=None):
        """Jupyter version"""
        text_input = widgets.Text(
            value=name or 'concrete_db',
            description='DB Name:',
            style={'description_width': 'initial'}
        )

        button = widgets.Button(
            description="Create Database",
            button_style='success'
        )
        
        output = widgets.Output()
        
        def on_button_clicked(b):
            with output:
                clear_output()
                self.concrete_db = bd.Database(text_input.value)
                if self.concrete_db.name not in bd.databases:
                    self.concrete_db.register()
                print(f"Concrete database created: {text_input.value}")
        
        button.on_click(on_button_clicked)
        
        display(widgets.VBox([
            widgets.Label('Create Concrete Database'),
            text_input,
            button,
            output
        ]))
    
    def _create_concrete_database_cli(self, name=None):
        """CLI version"""
        if name is None:
            name = questionary.text(
                message="Concrete database name"
            ).ask()
        self.concrete_db = bd.Database(name)
        if self.concrete_db.name not in bd.databases:
            self.concrete_db.register()
        print(f"✓ Concrete database created: {name}")
    
        # CONCRETE DATABASE SELECTION

    def select_concrete_database(self) :
        """
        Select concrete database.
        """
        if self.is_jupyter:
            self._select_concrete_database_jupyter()
        else:
            self._select_concrete_database_cli()

    def _select_concrete_database_jupyter(self):
        """
        Jupyter version of select_concrete_database

        """
        db_names = list(bd.databases)
        
        dropdown = widgets.Dropdown(
            options=db_names + ["Create a new database"],
            description='Concrete Database:',
            style={'description_width': 'initial'}
        )

        output = widgets.Output()
        
        def on_change(change):
            if change['type'] == 'change' and change['name'] == 'value':
                with output:
                    clear_output()
                    if dropdown.value == "Create a new database" :
                        self.create_concrete_database()
                    else :
                        self.concrete_db = bd.Database(dropdown.value)
                        print(f"Concrete database: {dropdown.value}")
        
        dropdown.observe(on_change)

        display(widgets.VBox([
            widgets.Label('Select Concrete Database'),
            dropdown,
            output
        ]))

    def _select_concrete_database_cli(self):
        """CLI version"""
        concrete_db_name = questionary.select(
            "Select Concrete Database ", 
            choices=list(bd.databases) + ["Create a new database"],
            use_arrow_keys=True,
            qmark="?",
            pointer=">"
        ).ask()
        if concrete_db_name == "Create a new database" :
            self.create_concrete_database()
        else :
            self.concrete_db = bd.Database(concrete_db_name)
            print(f"Concrete database: {concrete_db_name}")

    
    # LOAD INGREDIENTS
    
    def load_ingredients(self):
        """
        Load ingredients from ecoinvent
        
        """
        if self.techno_db is None:
            print("Please select technosphere database first!")
            return
        
        print(self.techno_db)
        self.ingredients = {}
        for ingredient, processes in PROD_PROCESSES.items():
            self.ingredients[ingredient] = {}
            for key, info in processes.items():
                node = bd.get_node(
                    database=self.techno_db.name,
                    name=info['name'],
                    location=info['location']
                )
                self.ingredients[ingredient][key] = node
        
        print(f"Loaded {len(self.ingredients)} ingredient categories.")
    
    # BUILD RECIPE
    
    def build_recipe(self):
        """
        Build recipe
        
        """
        if self.is_jupyter:
            self._build_recipe_jupyter()
        else:
            self._build_recipe_cli()
    
    def _build_recipe_jupyter(self):
        """
        Jupyter version of build_recipe
        
        """
        if self.ingredients is None:
            print("Please load ingredients first!")
            return
        
        self.recipe = {}
        list_ingredients = list(self.ingredients.items())
        current_index = [0] # Important que ce soit dans une liste

        main_output = widgets.Output()

        def show_ingredient(index):
            """
            Display widget for a specific ingredient
            
            """
            if index >= len(list_ingredients):
                # Recipe is done, a summary is displayed
                with main_output:
                    clear_output()
                    print("Recipe complete!")
                    print("\nRecipe summary:")
                    for cat, data in self.recipe.items():
                        print(f"  • {cat}: {data['amount']} {data['process']['unit']}")
                return
            
            ingredient, processes = list_ingredients[index]
            
            with main_output:
                clear_output()
                print(
                    f"ingredient {
                        index + 1
                        }/{len(list_ingredients)}: {ingredient.upper()}")
                print('─' * 60)
                
                # Process selection
                process_dropdown = widgets.Dropdown(
                    options={k: v for k, v in processes.items()},
                    description='Process:',
                    style={'description_width': 'initial'}
                )
                unit_tmp = process_dropdown.value["unit"]
                # Amount input
                amount_input = widgets.FloatText(
                    value=DEFAULT_AMOUNTS.get(ingredient, 0),
                    description=f"Amount ({unit_tmp}):",
                    style={'description_width': 'initial'}
                )
                
                # Next button
                next_button = widgets.Button(
                    description=f"Next →",
                    button_style='success',
                    icon='check'
                )
                
                status_output = widgets.Output()
                
                def on_next_clicked(b):
                    # Save current recipe
                    self.recipe[ingredient] = {
                        "process": process_dropdown.value,
                        "amount": amount_input.value
                    }
                    
                    with status_output:
                        clear_output()
                        print(f"✓ {ingredient}: {amount_input.value} {process_dropdown.value['unit']}")
                    
                    # Move to next ingredient
                    current_index[0] += 1
                    show_ingredient(current_index[0])
                
                next_button.on_click(on_next_clicked)
                
                display(widgets.VBox([
                    process_dropdown,
                    amount_input,
                    next_button,
                    status_output
                ]))
        
        display(main_output)
        show_ingredient(0) 
    
    def _build_recipe_cli(self):
        """
        CLI version of build_recipe.
        """
        if self.ingredients is None:
            print("Please load ingredients first!")
            return
        
        self.recipe = {}

        for ingredient, processes in self.ingredients.items():
            choices = [f"{k}|{v['unit']}" for k,v in processes.items()]
            # Select process
            answer = questionary.select(
                message=f"Which process for {ingredient}?",
                choices=choices,
                use_arrow_keys=True,
                qmark="?",
                pointer=">"
            ).ask().split("|")
            chosen_process = processes[answer[0]]
            
            # Select amount
            amount_str = questionary.text(
                message=f'Amount for {ingredient}?',
                default=str(DEFAULT_AMOUNTS.get(ingredient, 0))
            ).ask()
            amount = float(amount_str)
            
            self.recipe[ingredient] = {
                "process": chosen_process,
                "amount": amount
            }
            print(f"{ingredient}: {amount} {chosen_process['unit']}")
    
    # CREATE CONCRETE NODE
    
    def create_concrete_node(self, name="concrete_mix", **kwargs):
        """
        Create the concrete node
        
        """
        if not self.recipe:
            print("Please build recipe first!")
            return None
        
        # Initialize node
        code = name.replace(' ', '_')
        now = datetime.today()
        
        node_dict = {
            (self.concrete_db.name, code): {
                "name": name,
                "unit": "m3",
                "location": kwargs.get("location", "FR"),
                "comment": kwargs.get("comment", ""),
                "date": f"{now.year}-{now.month}-{now.day}-{now.hour}h{now.minute}",
                "exchanges": []
            }
        }
        
        # Write to database
        self.concrete_db.write(node_dict)
        
        # Get node
        node = bd.get_node(
            database=self.concrete_db.name,
            code=code
        )
        
        # Add production exchange
        node.new_edge(
            input=node.key,
            amount=1.0,
            type="production"
        ).save()
        
        # Add technosphere exchanges
        for ingredient, data in self.recipe.items():
            node.new_edge(
                input=data["process"].key,
                amount=data["amount"],
                type="technosphere"
            ).save()
        
        #Add mass attributes to node (only kilograms)
        node['mass'] = sum([
            e['amount'] for e in node.technosphere()
            if bd.get_node(
                database= e['input'][0],
                code = e['input'][1]
                )['unit']=='kilogram'
            ])
        
        node.save()

        print(f"Created concrete node: {name}")
        
        return node
    

    def run_all_cli(self, concrete_name="test_concrete", **kwargs):
        """Run entire workflow in CLI mode (for scripts)"""
        if self.is_jupyter:
            print("This method is only for CLI mode. Use individual steps in Jupyter.")
            return None
        
        self.select_project()
        self.select_technosphere()
        self.select_biosphere()
        self.select_concrete_database()
        self.load_ingredients()
        self.build_recipe()
        return self.create_concrete_node(concrete_name, **kwargs)

