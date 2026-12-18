"""Multi-department 20-MCQ Assessment, Career Recommendation, and Skill Gap engine.

Supports IT / Computer Science, Mechanical Engineering, Electrical Engineering,
Civil Engineering, Commerce & Management, Science, and a clearly labeled
General Career & Aptitude fallback for any other department or branch.
"""

from __future__ import annotations

import re
from typing import Any

DEPARTMENT_OPTIONS: list[str] = [
    "IT / Computer Science",
    "Mechanical Engineering",
    "Electrical Engineering",
    "Civil Engineering",
    "Commerce & Management",
    "Science",
    "Other",
]

DEGREE_OPTIONS: list[str] = [
    "B.Tech / B.E.",
    "BCA",
    "MCA",
    "B.Sc.",
    "M.Sc.",
    "B.Com",
    "M.Com",
    "BBA",
    "MBA",
    "Diploma",
    "Other",
]

CAREER_INTEREST_AREAS: list[str] = [
    "Software & IT",
    "Data & Analytics",
    "Core Mechanical / Manufacturing",
    "Core Electrical / Power & Automation",
    "Core Civil / Infrastructure",
    "Finance, Accounting & Banking",
    "Business, Operations & HR",
    "Digital Marketing & Growth",
    "Science, Research & Quality",
]


def _q(
    qid: str,
    subject: str,
    difficulty: str,
    question: str,
    options: list[str],
    answer: str,
    explanation: str,
) -> dict[str, Any]:
    assert len(options) == 4 and answer in options, f"Invalid MCQ {qid}"
    return {
        "id": qid,
        "skill": subject,
        "difficulty": difficulty,
        "question": question,
        "options": options,
        "answer": answer,
        "explanation": explanation,
    }


# ------------------------------------------------------------------------------
# 20-Question Department Banks (Basic / Intermediate / Advanced)
# ------------------------------------------------------------------------------

DEPARTMENT_QUESTIONS: dict[str, list[dict[str, Any]]] = {
    "IT / Computer Science": [
        _q("IT_1", "Programming", "Basic", "Which Python data structure stores unique items and removes duplicates automatically?", ["list", "tuple", "set", "string"], "set", "Sets store unique hashable elements."),
        _q("IT_2", "Programming", "Intermediate", "In OOP, what does polymorphism allow?", ["Hiding private fields only", "Objects of different classes responding to the same method interface", "Compiling code without syntax checks", "Running code without memory allocation"], "Objects of different classes responding to the same method interface", "Polymorphism lets distinct types implement a shared interface differently."),
        _q("IT_3", "Programming", "Advanced", "Why is `with open(...) as f:` preferred over manually calling `open()` and `close()`?", ["It automatically closes the file even if an exception occurs", "It encrypts the file automatically", "It doubles disk read speed", "It converts text files into binary"], "It automatically closes the file even if an exception occurs", "Context managers guarantee deterministic resource cleanup."),
        _q("IT_4", "DBMS & SQL", "Basic", "Which SQL clause filters grouped records after `GROUP BY`?", ["WHERE", "HAVING", "ORDER BY", "DISTINCT"], "HAVING", "HAVING filters groups after aggregation."),
        _q("IT_5", "DBMS & SQL", "Intermediate", "Which database normal form removes transitive dependencies between non-key attributes?", ["1NF", "2NF", "3NF", "UNF"], "3NF", "Third Normal Form eliminates transitive dependencies on the primary key."),
        _q("IT_6", "DBMS & SQL", "Advanced", "What does an ACID transaction's 'Isolation' property ensure?", ["Data is backed up to cloud storage", "Concurrent transactions do not interfere with each other's intermediate states", "All tables have foreign keys", "Queries run in O(1) time"], "Concurrent transactions do not interfere with each other's intermediate states", "Isolation prevents dirty/uncommitted reads between concurrent transactions."),
        _q("IT_7", "Data Structures", "Basic", "Which data structure follows Last-In, First-Out (LIFO) order?", ["Queue", "Stack", "Linked List", "Binary Heap"], "Stack", "Stacks push and pop from the top (LIFO)."),
        _q("IT_8", "Data Structures", "Intermediate", "What is the worst-case time complexity of Binary Search on a sorted array of n elements?", ["O(1)", "O(log n)", "O(n)", "O(n log n)"], "O(log n)", "Binary search halves the search interval each step."),
        _q("IT_9", "Data Structures", "Advanced", "Which traversal of a Binary Search Tree (BST) outputs elements in sorted ascending order?", ["Preorder", "Inorder", "Postorder", "Level-order"], "Inorder", "Left -> Root -> Right visits BST keys in ascending order."),
        _q("IT_10", "Operating Systems", "Basic", "What is the primary role of an Operating System kernel?", ["Design HTML pages", "Manage CPU scheduling, memory, and hardware resources", "Compile JavaScript in browsers", "Store user passwords in plain text"], "Manage CPU scheduling, memory, and hardware resources", "The kernel mediates hardware access, memory, and process scheduling."),
        _q("IT_11", "Operating Systems", "Intermediate", "Which condition is NOT one of the four Coffman conditions required for a deadlock?", ["Mutual Exclusion", "Hold and Wait", "Circular Wait", "Round-Robin Scheduling"], "Round-Robin Scheduling", "The four deadlock conditions are Mutual Exclusion, Hold & Wait, No Preemption, and Circular Wait."),
        _q("IT_12", "Computer Networks", "Basic", "Which protocol translates human-readable domain names (like example.com) into IP addresses?", ["DHCP", "DNS", "SMTP", "FTP"], "DNS", "Domain Name System resolves hostnames to IP addresses."),
        _q("IT_13", "Computer Networks", "Intermediate", "At which OSI layer does a standard network router primarily forward packets using IP addresses?", ["Physical Layer (1)", "Data Link Layer (2)", "Network Layer (3)", "Application Layer (7)"], "Network Layer (3)", "Routers operate at Layer 3 (Network) using IP routing."),
        _q("IT_14", "Software Engineering", "Basic", "In Git, which command creates a local copy of an existing remote repository?", ["git push", "git clone", "git merge", "git rebase"], "git clone", "`git clone` copies the remote repository and history locally."),
        _q("IT_15", "Software Engineering", "Intermediate", "Why are automated unit tests written before refactoring application code?", ["To verify existing behavior does not break after changes", "To eliminate the need for databases", "To replace version control", "To bypass code reviews"], "To verify existing behavior does not break after changes", "Unit tests provide a regression safety net during refactoring."),
        _q("IT_16", "Web Development", "Basic", "Which HTTP method is conventionally used to retrieve a resource without modifying server state?", ["GET", "POST", "DELETE", "PATCH"], "GET", "GET requests read data idempotently without changing state."),
        _q("IT_17", "Web Development", "Intermediate", "What does HTTP status code `404` indicate?", ["Server crashed", "Requested resource was not found", "Request succeeded", "Authentication token expired"], "Requested resource was not found", "404 Not Found means the target endpoint/resource does not exist."),
        _q("IT_18", "Aptitude & Math", "Basic", "A student solves 18 out of 24 coding problems correctly. What is their accuracy percentage?", ["70%", "72%", "75%", "80%"], "75%", "18 / 24 = 3 / 4 = 75%."),
        _q("IT_19", "Aptitude & Math", "Intermediate", "If a REST API processes 150 requests per minute, how many requests does it handle in 2 hours 20 minutes?", ["18,000", "21,000", "15,000", "24,000"], "21,000", "140 minutes * 150 req/min = 21,000 requests."),
        _q("IT_20", "Aptitude & Math", "Advanced", "A system has 2 independent servers each with 90% uptime. What is the probability that at least one server is up?", ["81%", "90%", "99%", "95%"], "99%", "1 - (0.10 * 0.10) = 0.99 = 99%."),
    ],
    "Mechanical Engineering": [
        _q("ME_1", "Engineering Mechanics", "Basic", "What is the SI unit of torque (moment of a force)?", ["Newton (N)", "Newton-meter (N·m)", "Pascal (Pa)", "Joule/second (W)"], "Newton-meter (N·m)", "Torque equals force times perpendicular lever arm (N·m)."),
        _q("ME_2", "Engineering Mechanics", "Intermediate", "According to Lami's theorem, three coplanar concurrent forces in equilibrium are proportional to:", ["Cosine of the angle between the other two", "Sine of the angle between the other two", "Tangent of the adjacent angle", "Square of the opposing angle"], "Sine of the angle between the other two", "Lami's theorem states F1/sin(a) = F2/sin(b) = F3/sin(c)."),
        _q("ME_3", "Engineering Mechanics", "Advanced", "In a simply supported beam with a central point load W and span L, where does the maximum bending moment occur?", ["At the supports (WL/4)", "At mid-span (WL/4)", "At quarter-span (WL/2)", "Uniformly WL/8 everywhere"], "At mid-span (WL/4)", "Reaction is W/2; at L/2, M_max = (W/2)*(L/2) = WL/4."),
        _q("ME_4", "Thermodynamics", "Basic", "Which law of thermodynamics defines temperature and thermal equilibrium?", ["Zeroth Law", "First Law", "Second Law", "Third Law"], "Zeroth Law", "The Zeroth Law establishes thermal equilibrium and temperature measurement."),
        _q("ME_5", "Thermodynamics", "Intermediate", "What is the theoretical maximum thermal efficiency of a Carnot engine operating between 600 K and 300 K?", ["25%", "50%", "66.7%", "75%"], "50%", "eta = 1 - T_low/T_high = 1 - 300/600 = 0.50 (50%)."),
        _q("ME_6", "Thermodynamics", "Advanced", "Which thermodynamic cycle is the idealized standard for a compression-ignition (diesel) engine?", ["Otto cycle", "Diesel cycle", "Brayton cycle", "Rankine cycle"], "Diesel cycle", "Diesel engines follow constant-pressure heat addition in the Diesel cycle."),
        _q("ME_7", "Fluid Mechanics", "Basic", "What does Bernoulli's equation relate along a steady, incompressible, frictionless streamline?", ["Mass, density, and viscosity", "Pressure energy, kinetic energy, and potential energy", "Torque, RPM, and power", "Conductivity, voltage, and current"], "Pressure energy, kinetic energy, and potential energy", "Bernoulli expresses conservation of mechanical energy per unit weight/volume."),
        _q("ME_8", "Fluid Mechanics", "Intermediate", "Which dimensionless number predicts whether pipe flow is laminar or turbulent?", ["Mach number", "Reynolds number", "Prandtl number", "Weber number"], "Reynolds number", "Reynolds number compares inertial forces to viscous forces."),
        _q("ME_9", "Fluid Mechanics", "Advanced", "In fully developed laminar flow through a circular pipe, the Reynolds number is generally:", ["Below 2000", "Between 4000 and 10000", "Above 10000", "Equal to 1"], "Below 2000", "Internal pipe flow transitions above Re ~ 2000–2300."),
        _q("ME_10", "Manufacturing", "Basic", "Which manufacturing process shapes molten metal by pouring it into a mold cavity?", ["Forging", "Casting", "Extrusion", "Turning"], "Casting", "Casting pours liquid metal into a mold to solidify."),
        _q("ME_11", "Manufacturing", "Intermediate", "Which operation on a lathe reduces the diameter of a cylindrical workpiece along its axis?", ["Facing", "Turning", "Knurling", "Reaming"], "Turning", "Cylindrical turning removes material along the outer diameter."),
        _q("ME_12", "Manufacturing", "Advanced", "What does a 'clearance fit' ensure between a shaft and a hole?", ["The shaft is always larger than the hole", "There is always positive space (clearance) allowing relative motion", "Parts require hydraulic press assembly", "Zero tolerance is needed"], "There is always positive space (clearance) allowing relative motion", "In a clearance fit, minimum hole size exceeds maximum shaft size."),
        _q("ME_13", "Machine Design", "Basic", "Factor of Safety (FoS) for ductile materials under static loading is defined as:", ["Ultimate stress / Working stress", "Yield strength / Working (allowable) stress", "Working stress / Yield strength", "Shear modulus / Young's modulus"], "Yield strength / Working (allowable) stress", "Ductile design uses yield strength as the failure criterion."),
        _q("ME_14", "Machine Design", "Intermediate", "Which key or component transmits torque between a shaft and a mounted pulley/gear?", ["Cotter", "Key (such as a sunk key)", "Circlip", "Oil seal"], "Key (such as a sunk key)", "Keys lock hubs rotationally to shafts to transmit torque."),
        _q("ME_15", "CAD/CAM", "Basic", "What does 'CAM' stand for in mechanical engineering?", ["Computer Aided Manufacturing", "Computer Assisted Mechanics", "Centralized Assembly Machine", "Calculated Angular Motion"], "Computer Aided Manufacturing", "CAM uses software to generate toolpaths and control CNC machines."),
        _q("ME_16", "CAD/CAM", "Intermediate", "In CNC programming, which standard code family controls tool motion (rapid, linear, circular interpolation)?", ["G-codes", "HTML tags", "SQL triggers", "MAC addresses"], "G-codes", "G-codes govern CNC geometry and motion commands."),
        _q("ME_17", "Core Mechanical", "Basic", "What does Poisson's ratio measure in elasticity?", ["Ratio of shear stress to shear strain", "Ratio of lateral strain to longitudinal strain", "Ratio of load to area", "Ratio of mass to volume"], "Ratio of lateral strain to longitudinal strain", "Poisson's ratio = -(lateral strain / axial strain)."),
        _q("ME_18", "Core Mechanical", "Intermediate", "Adding chromium (typically >=10.5%) to steel primarily produces:", ["Cast iron", "Stainless steel with corrosion resistance", "Brass", "High-speed copper"], "Stainless steel with corrosion resistance", "Chromium forms a passive oxide layer giving stainless steel corrosion resistance."),
        _q("ME_19", "Mathematics & Aptitude", "Basic", "A gear with 20 teeth drives a gear with 60 teeth. If the driver spins at 900 RPM, what is the driven gear speed?", ["300 RPM", "450 RPM", "1800 RPM", "2700 RPM"], "300 RPM", "N2 = N1 * (T1 / T2) = 900 * (20 / 60) = 300 RPM."),
        _q("ME_20", "Mathematics & Aptitude", "Intermediate", "A machine produces 240 parts in 4 hours with a 5% defect rate. How many good parts are produced in 6 hours?", ["342", "360", "324", "350"], "342", "Rate = 60 parts/hr -> 360 total in 6 hrs -> 95% * 360 = 342 good parts."),
    ],
    "Electrical Engineering": [
        _q("EE_1", "Circuit Theory", "Basic", "According to Ohm's Law, if resistance doubles while voltage remains constant, current:", ["Doubles", "Halves", "Stays the same", "Becomes zero"], "Halves", "I = V / R; doubling R halves I."),
        _q("EE_2", "Circuit Theory", "Intermediate", "Kirchhoff's Current Law (KCL) is a direct consequence of conservation of:", ["Energy", "Electric charge", "Magnetic flux", "Momentum"], "Electric charge", "Charge entering a node equals charge leaving it."),
        _q("EE_3", "Circuit Theory", "Advanced", "Under Thevenin's theorem, maximum power is transferred to a purely resistive load when:", ["Load resistance equals zero", "Load resistance equals Thevenin equivalent resistance (R_L = R_th)", "Load resistance is infinite", "Source voltage is zero"], "Load resistance equals Thevenin equivalent resistance (R_L = R_th)", "Maximum power transfer occurs when R_L = R_th."),
        _q("EE_4", "Electrical Machines", "Basic", "On which principle does a power transformer operate?", ["Electrostatic induction", "Mutual electromagnetic induction", "Piezoelectric effect", "Thermionic emission"], "Mutual electromagnetic induction", "Changing flux in the primary induces EMF in the secondary."),
        _q("EE_5", "Electrical Machines", "Intermediate", "Why is a transformer core laminated using thin silicon steel sheets?", ["To increase copper resistance", "To reduce eddy current losses", "To decrease voltage ratio", "To stop magnetic flux completely"], "To reduce eddy current losses", "Laminations break eddy-current paths and limit core loss."),
        _q("EE_6", "Electrical Machines", "Advanced", "In a 3-phase induction motor at standstill (start), what is the value of rotor slip `s`?", ["0", "0.5", "1", "Infinity"], "1", "Slip s = (Ns - N)/Ns; at N = 0, s = 1."),
        _q("EE_7", "Power Systems", "Basic", "In India, what is the standard AC grid frequency?", ["50 Hz", "60 Hz", "100 Hz", "25 Hz"], "50 Hz", "India's power grid operates at 50 Hz."),
        _q("EE_8", "Power Systems", "Intermediate", "Why is electrical power transmitted over long distances at very high voltage?", ["To reduce I²R transmission line losses for a given power", "To increase wire weight", "To eliminate transformers", "To slow down current speed"], "To reduce I²R transmission line losses for a given power", "Higher voltage lowers current I for the same power, reducing I²R loss."),
        _q("EE_9", "Power Systems", "Advanced", "Which device disconnects a faulted power system section automatically under short-circuit conditions?", ["Wattmeter", "Circuit breaker (triggered by protective relay)", "Capacitor bank", "Potentiometer"], "Circuit breaker (triggered by protective relay)", "Relays sense faults and trip circuit breakers to isolate sections."),
        _q("EE_10", "Control Systems", "Basic", "What distinguishes a closed-loop control system from an open-loop system?", ["Use of feedback from the output to reduce error", "Absence of sensors", "Using only AC power", "No reference input"], "Use of feedback from the output to reduce error", "Closed-loop systems measure output and feed it back to compare with the setpoint."),
        _q("EE_11", "Control Systems", "Intermediate", "In a PID controller, which term responds directly to the accumulated past error to eliminate steady-state error?", ["Proportional (P)", "Integral (I)", "Derivative (D)", "Feedforward gain"], "Integral (I)", "Integral action integrates error over time to drive steady-state error to zero."),
        _q("EE_12", "Electrical Measurements", "Basic", "How should an ideal ammeter be connected to measure current through a resistor?", ["In parallel with the resistor", "In series with the resistor", "Across the ground terminal only", "Disconnected from the circuit"], "In series with the resistor", "Ammeters go in series and have very low internal resistance."),
        _q("EE_13", "Electrical Measurements", "Intermediate", "Which bridge circuit is commonly used to measure an unknown medium resistance accurately?", ["Wheatstone bridge", "Wien bridge", "Schering bridge", "Maxwell inductance bridge"], "Wheatstone bridge", "Wheatstone bridge balances ratios to determine unknown DC resistance."),
        _q("EE_14", "Power Electronics", "Basic", "What does a rectifier circuit convert?", ["DC to AC", "AC to DC", "High frequency to low frequency", "Mechanical energy to electrical energy"], "AC to DC", "Rectifiers convert alternating current to direct current."),
        _q("EE_15", "Power Electronics", "Intermediate", "Which semiconductor switch is widely used in high-frequency DC-DC converters and motor drives?", ["IGBT / MOSFET", "Carbon resistor", "Mercury barometer", "Zener diode only"], "IGBT / MOSFET", "MOSFETs and IGBTs handle fast controlled switching in power converters."),
        _q("EE_16", "Core Electronics", "Basic", "Which logic gate outputs HIGH (1) ONLY when all of its inputs are HIGH (1)?", ["OR", "AND", "XOR", "NAND"], "AND", "AND returns 1 only when all inputs equal 1."),
        _q("EE_17", "Core Electronics", "Intermediate", "In a forward-biased silicon PN junction diode, the approximate barrier potential drop is:", ["0.1 V", "0.7 V", "3.3 V", "12 V"], "0.7 V", "Standard silicon diodes drop ~0.7 V when forward-biased."),
        _q("EE_18", "Core Electronics", "Advanced", "A 4-bit binary counter can represent how many distinct states?", ["8", "16", "32", "4"], "16", "2^4 = 16 states (0000 to 1111)."),
        _q("EE_19", "Mathematics & Aptitude", "Basic", "A 230 V heater draws 5 A current. What is the electrical power consumed?", ["46 W", "235 W", "1150 W", "575 W"], "1150 W", "P = V * I = 230 * 5 = 1150 W."),
        _q("EE_20", "Mathematics & Aptitude", "Intermediate", "Two 10-ohm resistors are connected in parallel across a 20 V DC supply. What is the total supply current?", ["1 A", "2 A", "4 A", "10 A"], "4 A", "R_eq = 10/2 = 5 ohm -> I = 20 / 5 = 4 A."),
    ],
    "Civil Engineering": [
        _q("CE_1", "Structural Engineering", "Basic", "In reinforced concrete (RCC), steel bars are primarily added to resist:", ["Compressive stress only", "Tensile stress", "Thermal expansion only", "Soil moisture"], "Tensile stress", "Concrete is strong in compression and weak in tension; steel carries tension."),
        _q("CE_2", "Structural Engineering", "Intermediate", "What is a cantilever beam?", ["A beam fixed at both ends", "A beam fixed at one end and free at the other", "A beam resting on three rollers", "A purely vertical column"], "A beam fixed at one end and free at the other", "Cantilevers project horizontally from a single fixed support."),
        _q("CE_3", "Structural Engineering", "Advanced", "In limit state design (IS 456), partial safety factors for concrete and steel in flexure are typically:", ["1.0 and 1.0", "1.5 and 1.15", "2.5 and 2.0", "3.0 and 1.5"], "1.5 and 1.15", "IS 456 uses gamma_m = 1.5 for concrete and 1.15 for steel."),
        _q("CE_4", "Surveying", "Basic", "Which surveying instrument is used to measure horizontal and vertical angles accurately?", ["Plumb bob", "Theodolite / Total Station", "Slump cone", "Vicat needle"], "Theodolite / Total Station", "Theodolites and Total Stations measure horizontal/vertical angles."),
        _q("CE_5", "Surveying", "Intermediate", "What does a 'Bench Mark' (BM) represent in leveling?", ["A point of known elevation (Reduced Level)", "The center of a roundabout", "A soil compaction test", "The width of a road"], "A point of known elevation (Reduced Level)", "Bench marks are fixed reference points with known elevation."),
        _q("CE_6", "Surveying", "Advanced", "Contour lines that are spaced very closely together on a topographic map indicate:", ["Flat terrain", "A steep slope", "A river bed", "Uniformly level ground"], "A steep slope", "Close contour spacing means rapid elevation change over short horizontal distance."),
        _q("CE_7", "Building Materials", "Basic", "Which test determines the normal consistency and setting times of cement?", ["Slump test", "Vicat apparatus test", "Los Angeles abrasion test", "CBR test"], "Vicat apparatus test", "Vicat needle tests initial/final setting time and standard consistency."),
        _q("CE_8", "Building Materials", "Intermediate", "For Ordinary Portland Cement (OPC), initial setting time as per IS standards should not be less than:", ["5 minutes", "30 minutes", "10 hours", "24 hours"], "30 minutes", "OPC must remain workable for at least 30 minutes before initial set."),
        _q("CE_9", "Concrete Technology", "Basic", "What does the concrete Slump Test primarily measure?", ["Compressive strength at 28 days", "Workability (consistency) of fresh concrete", "Permeability of hardened slabs", "Steel corrosion rate"], "Workability (consistency) of fresh concrete", "Slump measures fresh concrete consistency and flowability."),
        _q("CE_10", "Concrete Technology", "Intermediate", "In M20 grade concrete, what does '20' represent?", ["20 kg of cement per bag", "Characteristic compressive strength of 20 MPa (N/mm²) at 28 days", "20% water content", "Maximum aggregate size 20 cm"], "Characteristic compressive strength of 20 MPa (N/mm²) at 28 days", "M20 denotes a mix with 20 N/mm² characteristic 28-day strength."),
        _q("CE_11", "Concrete Technology", "Advanced", "Increasing the water-cement ratio beyond optimal hydration requirements generally:", ["Increases concrete strength", "Decreases concrete compressive strength and durability", "Eliminates shrinkage cracks", "Turns cement into steel"], "Decreases concrete compressive strength and durability", "Excess water leaves pores after evaporation, weakening the paste."),
        _q("CE_12", "Geotechnical Engineering", "Basic", "Which test is used in highway engineering to evaluate subgrade soil strength for pavement design?", ["California Bearing Ratio (CBR) test", "Soundness test", "Charpy impact test", "Fineness modulus"], "California Bearing Ratio (CBR) test", "CBR gauges relative bearing capacity of subgrade soils."),
        _q("CE_13", "Geotechnical Engineering", "Intermediate", "Atterberg limits (Liquid Limit, Plastic Limit) classify which type of soils?", ["Clean coarse gravel", "Fine-grained cohesive soils (clays/silts)", "Solid bedrock", "Asphalt mixtures"], "Fine-grained cohesive soils (clays/silts)", "Atterberg limits measure plasticity behavior of fine-grained soils."),
        _q("CE_14", "Geotechnical Engineering", "Advanced", "When is a deep pile foundation preferred over a shallow isolated footing?", ["When top soil layers have low bearing capacity near the surface", "When loads are very light on hard rock", "Only for garden boundary walls", "To avoid excavation permits"], "When top soil layers have low bearing capacity near the surface", "Piles transfer heavy structural loads down to deeper competent strata."),
        _q("CE_15", "Construction Management", "Basic", "In project scheduling (CPM), what is the Critical Path?", ["The shortest path with maximum slack", "The longest sequence of dependent activities determining minimum project duration", "The path with zero cost", "A list of site safety helmets"], "The longest sequence of dependent activities determining minimum project duration", "Any delay on critical path activities delays project completion."),
        _q("CE_16", "Construction Management", "Intermediate", "Why is curing concrete with water for 7–14 days essential after casting?", ["To keep cement particles hydrated so concrete gains designed strength", "To wash away aggregates", "To make steel rust", "To cool reinforcement bars"], "To keep cement particles hydrated so concrete gains designed strength", "Moisture retention enables continuous hydration and prevents plastic shrinkage."),
        _q("CE_17", "Hydraulics & Environment", "Basic", "What does BOD (Biochemical Oxygen Demand) indicate in wastewater analysis?", ["Organic pollution load biodegradable by microorganisms", "Turbidity of drinking water only", "Hardness caused by calcium", "Water pressure in pipes"], "Organic pollution load biodegradable by microorganisms", "Higher BOD indicates more biodegradable organic matter consuming dissolved oxygen."),
        _q("CE_18", "Hydraulics & Environment", "Intermediate", "Manning's formula is used in civil engineering to compute flow velocity in:", ["Closed pressurized oil pipelines only", "Open channels (canals, drains, sewers flowing partially full)", "Electrical transformers", "Steel trusses"], "Open channels (canals, drains, sewers flowing partially full)", "Manning's equation models uniform open-channel gravity flow."),
        _q("CE_19", "Mathematics & Aptitude", "Basic", "A rectangular foundation trench is 10 m long, 2 m wide, and 1.5 m deep. What is the excavated earth volume?", ["15 m³", "20 m³", "30 m³", "45 m³"], "30 m³", "Volume = 10 * 2 * 1.5 = 30 m³."),
        _q("CE_20", "Mathematics & Aptitude", "Intermediate", "A nominal 1:2:4 concrete mix uses 1 part cement, 2 parts sand, and 4 parts aggregate by volume. Out of 28 m³ total parts, how many parts are aggregate?", ["4 m³", "8 m³", "16 m³", "12 m³"], "16 m³", "4 / (1 + 2 + 4) = 4/7 -> (4/7) * 28 = 16 parts."),
    ],
    "Commerce & Management": [
        _q("CM_1", "Accounting", "Basic", "Which fundamental equation forms the basis of the Balance Sheet?", ["Revenue - Expenses = Cash", "Assets = Liabilities + Equity", "Profit = Assets + Sales", "Debits = Sales - Tax"], "Assets = Liabilities + Equity", "The accounting equation requires Assets to equal Liabilities plus Owner's Equity."),
        _q("CM_2", "Accounting", "Intermediate", "Under accrual accounting, when is revenue recorded?", ["Only when cash physically enters the bank", "When earned (goods delivered or services rendered), regardless of cash timing", "At the end of the next financial year", "Only after tax audit"], "When earned (goods delivered or services rendered), regardless of cash timing", "Accrual accounting recognizes revenue when earned and expenses when incurred."),
        _q("CM_3", "Accounting", "Advanced", "Which financial statement summarizes operating, investing, and financing cash movements over a period?", ["Balance Sheet", "Cash Flow Statement", "Trial Balance", "Bank Reconciliation"], "Cash Flow Statement", "Cash Flow Statement tracks Operating, Investing, and Financing cash inflows/outflows."),
        _q("CM_4", "Finance", "Basic", "What does ROI stand for in financial analysis?", ["Rate of Inflation", "Return on Investment", "Ratio of Income", "Reserve of Interest"], "Return on Investment", "ROI = (Net Gain / Cost of Investment) * 100."),
        _q("CM_5", "Finance", "Intermediate", "What does 'Working Capital' measure for a business?", ["Long-term fixed factory value", "Current Assets minus Current Liabilities (short-term liquidity)", "Total share capital issued", "Annual depreciation"], "Current Assets minus Current Liabilities (short-term liquidity)", "Working capital reflects short-term operational liquidity."),
        _q("CM_6", "Finance", "Advanced", "In capital budgeting, a project with Net Present Value (NPV) > 0 at the required discount rate:", ["Destroys shareholder value", "Adds value above the required return and is financially acceptable", "Has zero cash inflows", "Always has negative IRR"], "Adds value above the required return and is financially acceptable", "Positive NPV means discounted inflows exceed initial outlay."),
        _q("CM_7", "Business Management", "Basic", "Which framework analyzes Strengths, Weaknesses, Opportunities, and Threats?", ["SWOT Analysis", "FIFO Method", "Pareto Chart", "Gantt Chart"], "SWOT Analysis", "SWOT evaluates internal strengths/weaknesses and external opportunities/threats."),
        _q("CM_8", "Business Management", "Intermediate", "What is a KPI (Key Performance Indicator)?", ["A legal tax form", "A quantifiable metric tracking progress toward a business objective", "An accounting software license", "A warehouse inventory shelf"], "A quantifiable metric tracking progress toward a business objective", "KPIs measure operational or strategic goal performance."),
        _q("CM_9", "Economics", "Basic", "Under the Law of Demand (all else equal), when the price of a normal good rises, quantity demanded:", ["Increases", "Decreases", "Doubles immediately", "Becomes negative"], "Decreases", "Price and quantity demanded move inversely for normal goods."),
        _q("CM_10", "Economics", "Intermediate", "What does GDP (Gross Domestic Product) measure?", ["Total value of final goods and services produced within a country in a period", "Total government debt only", "Total stock market capitalization", "Only export tax revenue"], "Total value of final goods and services produced within a country in a period", "GDP measures domestic economic output."),
        _q("CM_11", "Excel", "Basic", "Which Excel tool summarizes large sales tables quickly by dragging fields into Rows, Columns, and Values?", ["PivotTable", "Spell Check", "Page Break", "Freeze Panes"], "PivotTable", "PivotTables aggregate tabular data interactively without manual formulas."),
        _q("CM_12", "Excel", "Intermediate", "In `=VLOOKUP(A2, D2:F50, 3, FALSE)`, what does `FALSE` mean?", ["Approximate match", "Exact match lookup", "Sort descending", "Ignore column 3"], "Exact match lookup", "FALSE enforces exact key matching."),
        _q("CM_13", "Excel", "Advanced", "Why is `XLOOKUP` or `INDEX/MATCH` preferred over `VLOOKUP`?", ["It can look up values to the left and does not break when columns are inserted", "It only works on numbers", "It automatically emails reports", "It removes all formulas"], "It can look up values to the left and does not break when columns are inserted", "INDEX/MATCH and XLOOKUP are direction-independent and resilient to column shifts."),
        _q("CM_14", "Business Analytics", "Basic", "Which chart best visualizes a company's monthly revenue trend across 12 months?", ["Line chart", "Pie chart", "Scatter plot without dates", "Word cloud"], "Line chart", "Line charts clearly show continuous time-series trends."),
        _q("CM_15", "Business Analytics", "Intermediate", "Why should missing customer order values NOT be replaced with zero when computing average order value?", ["Replacing missing records with 0 artificially lowers the true average", "Spreadsheets cannot store 0", "Zero breaks pie charts", "Databases reject 0"], "Replacing missing records with 0 artificially lowers the true average", "Missingness is distinct from zero value."),
        _q("CM_16", "Communication & Ethics", "Basic", "Before presenting financial results to leadership, what is the best way to make insights actionable?", ["Lead with key takeaways, clear KPIs, and data-backed recommendations", "Paste 500 raw ledger rows onto one slide", "Omit negative variances", "Use 3D pie charts for every table"], "Lead with key takeaways, clear KPIs, and data-backed recommendations", "Executive clarity relies on concise takeaways and honest metrics."),
        _q("CM_17", "Communication & Ethics", "Intermediate", "If you discover an error in a published monthly report sent to clients, what is the ethical action?", ["Notify stakeholders promptly and issue a corrected report with an explanation", "Hide the mistake until next year", "Delete the source file", "Blame the spreadsheet software"], "Notify stakeholders promptly and issue a corrected report with an explanation", "Transparency preserves trust and audit integrity."),
        _q("CM_18", "Aptitude & Reasoning", "Basic", "A product costs ₹800 and is sold for ₹1,000. What is the profit percentage on cost?", ["20%", "25%", "30%", "15%"], "25%", "Profit = 200; (200 / 800) * 100 = 25%."),
        _q("CM_19", "Aptitude & Reasoning", "Intermediate", "Monthly sales grew from ₹4,00,000 in Jan to ₹4,60,000 in Feb. What is the percentage growth?", ["12%", "15%", "18%", "20%"], "15%", "60,000 / 4,00,000 = 15%."),
        _q("CM_20", "Aptitude & Reasoning", "Advanced", "A retail store applies a 20% discount on a ₹2,500 item, then adds 18% GST on the discounted price. Final bill amount?", ["₹2,360", "₹2,450", "₹2,200", "₹2,500"], "₹2,360", "Discounted = 2500 * 0.8 = 2000; +18% GST = 2000 * 1.18 = ₹2,360."),
    ],
    "Science": [
        _q("SC_1", "Mathematics & Quantitative", "Basic", "If f(x) = 3x² + 2x, what is the derivative f'(x)?", ["6x + 2", "3x + 2", "6x²", "x³ + x²"], "6x + 2", "Power rule gives 6x + 2."),
        _q("SC_2", "Mathematics & Quantitative", "Intermediate", "What is the determinant of the 2x2 matrix [[4, 2], [1, 3]]?", ["10", "14", "8", "5"], "10", "ad - bc = (4*3) - (2*1) = 10."),
        _q("SC_3", "Statistics & Probability", "Basic", "Which measure of center is most resistant to extreme experimental outliers?", ["Mean", "Median", "Range", "Sum"], "Median", "Median depends on middle rank rather than extreme magnitudes."),
        _q("SC_4", "Statistics & Probability", "Intermediate", "Two fair 6-sided dice are rolled. What is the probability of getting a sum of 7?", ["1/6", "1/12", "1/9", "5/36"], "1/6", "6 favorable pairs out of 36 outcomes = 6/36 = 1/6."),
        _q("SC_5", "Statistics & Probability", "Advanced", "If a hypothesis test gives p = 0.01 at alpha = 0.05, what do we conclude?", ["Reject the null hypothesis", "Accept the null hypothesis as 100% true", "Increase alpha to 0.50", "Discard the experiment"], "Reject the null hypothesis", "p <= alpha indicates statistically significant evidence against H0."),
        _q("SC_6", "Analytical Reasoning", "Basic", "In a controlled experiment, why is a control group included?", ["To serve as a baseline for comparing the treatment effect", "To double the cost of the lab", "To avoid collecting measurements", "To remove random sampling"], "To serve as a baseline for comparing the treatment effect", "Control groups isolate the effect of the tested variable."),
        _q("SC_7", "Analytical Reasoning", "Intermediate", "A strong correlation (r = 0.92) between two variables proves:", ["Strong linear association, though causation requires controlled study", "Direct one-way causation automatically", "Zero measurement error", "Non-linear independence"], "Strong linear association, though causation requires controlled study", "Correlation does not automatically establish causation."),
        _q("SC_8", "Scientific Computing", "Basic", "Which Python library provides fast n-dimensional arrays for scientific computation?", ["NumPy", "Tkinter", "Flask", "SQLite"], "NumPy", "NumPy is the foundational numerical array library in Python."),
        _q("SC_9", "Scientific Computing", "Intermediate", "Why is random train/test splitting used when validating predictive models on scientific datasets?", ["To verify generalization on unseen observations", "To delete noisy rows permanently", "To make R² equal 1.0", "To avoid plotting residuals"], "To verify generalization on unseen observations", "Held-out evaluation prevents overfitting."),
        _q("SC_10", "Research Methodology", "Basic", "What makes a scientific result 'reproducible'?", ["Independent researchers can obtain consistent results using the same data and methods", "It is published once without methods", "It uses only proprietary undocumented tools", "Outliers are manually edited"], "Independent researchers can obtain consistent results using the same data and methods", "Reproducibility requires transparent methods and verifiable data."),
        _q("SC_11", "Research Methodology", "Intermediate", "Repeating a laboratory measurement 5 times and reporting mean ± standard deviation reduces the impact of:", ["Random measurement error", "Systematic calibration bias", "Broken instruments", "Unit conversion"], "Random measurement error", "Averaging repeated trials narrows random error."),
        _q("SC_12", "Subject Fundamentals", "Basic", "On the pH scale (at 25 °C), a neutral aqueous solution has a pH of:", ["0", "7", "14", "1"], "7", "pH 7 is neutral; <7 is acidic and >7 is basic."),
        _q("SC_13", "Subject Fundamentals", "Basic", "In physics, work done by a constant force F moving an object distance d in the direction of force is:", ["F / d", "F * d", "F + d", "F * d²"], "F * d", "W = F · d = Fd cos(0) = Fd."),
        _q("SC_14", "Subject Fundamentals", "Intermediate", "Which cellular organelle generates most of the ATP energy in eukaryotic cells?", ["Ribosome", "Mitochondrion", "Golgi apparatus", "Lysosome"], "Mitochondrion", "Mitochondria perform oxidative phosphorylation."),
        _q("SC_15", "Subject Fundamentals", "Advanced", "When light passes from air into glass (higher refractive index), its speed:", ["Increases", "Decreases while frequency stays constant", "Becomes infinite", "Frequency doubles"], "Decreases while frequency stays constant", "v = c/n drops in denser media while frequency remains invariant."),
        _q("SC_16", "Data Interpretation", "Basic", "Which chart best compares distribution, median, and outliers across three lab cohorts?", ["Box plot", "Pie chart", "3D funnel", "Text table only"], "Box plot", "Box plots visualize quartiles, median, and outliers side by side."),
        _q("SC_17", "Data Interpretation", "Intermediate", "A concentration curve has slope 0.5 absorbance units per mg/L. What concentration corresponds to 0.25 absorbance?", ["0.5 mg/L", "0.125 mg/L", "2.0 mg/L", "1.0 mg/L"], "0.5 mg/L", "0.25 / 0.5 = 0.5 mg/L."),
        _q("SC_18", "Aptitude & Problem Solving", "Basic", "A 200 mL solution contains 15% solute by volume. How many mL of solute are present?", ["15 mL", "30 mL", "45 mL", "25 mL"], "30 mL", "0.15 * 200 = 30 mL."),
        _q("SC_19", "Aptitude & Problem Solving", "Intermediate", "If a bacterial culture doubles every 30 minutes, how many times larger is it after 2 hours?", ["4 times", "8 times", "16 times", "32 times"], "16 times", "4 doubling intervals in 2 hours -> 2^4 = 16x."),
        _q("SC_20", "Aptitude & Problem Solving", "Advanced", "Sample A has mass 40 g and volume 8 cm³. Sample B has mass 60 g and volume 15 cm³. Which has higher density?", ["Sample A (5 g/cm³)", "Sample B (4 g/cm³)", "Both are equal", "Cannot be determined"], "Sample A (5 g/cm³)", "Density A = 40/8 = 5 g/cm³; Density B = 60/15 = 4 g/cm³."),
    ],
    "General": [
        _q("GN_1", "Logical Reasoning", "Basic", "Find the next number in the sequence: 3, 6, 12, 24, ?", ["36", "48", "30", "42"], "48", "Each term doubles the previous term."),
        _q("GN_2", "Logical Reasoning", "Intermediate", "All analysts are problem-solvers. Some graduates are analysts. Which conclusion MUST follow?", ["All graduates are analysts", "Some graduates are problem-solvers", "No graduates are problem-solvers", "All problem-solvers are graduates"], "Some graduates are problem-solvers", "If some graduates are analysts and all analysts are problem-solvers, those graduates are problem-solvers."),
        _q("GN_3", "Logical Reasoning", "Advanced", "In a team of 5 (A, B, C, D, E), A finishes before B, C finishes after D, and B finishes before D. Who finishes last?", ["A", "B", "C", "D"], "C", "Order: A -> B -> D -> C (E anywhere, C is after D who is after A,B)."),
        _q("GN_4", "Quantitative Aptitude", "Basic", "What is 25% of 360?", ["75", "80", "90", "108"], "90", "360 / 4 = 90."),
        _q("GN_5", "Quantitative Aptitude", "Intermediate", "A train travels 180 km in 3 hours. At the same speed, how far does it travel in 5 hours?", ["240 km", "300 km", "320 km", "270 km"], "300 km", "Speed = 60 km/h; 60 * 5 = 300 km."),
        _q("GN_6", "Quantitative Aptitude", "Advanced", "An item's price increases by 20% and is then reduced by 20%. Compared to the original price, the final price is:", ["The same", "4% lower", "4% higher", "2% lower"], "4% lower", "1.20 * 0.80 = 0.96 -> 4% lower."),
        _q("GN_7", "Communication", "Basic", "What makes a professional email to a recruiter or manager effective?", ["Clear subject line, concise message, polite closing, and accurate details", "Writing in all capital letters", "Using slang and emojis only", "Leaving the subject blank"], "Clear subject line, concise message, polite closing, and accurate details", "Structured, polite communication saves time and builds credibility."),
        _q("GN_8", "Communication", "Intermediate", "In an interview, what does the STAR method stand for?", ["Situation, Task, Action, Result", "Skill, Time, Attitude, Role", "Start, Think, Answer, Repeat", "Summary, Target, Analysis, Review"], "Situation, Task, Action, Result", "STAR structures behavioral answers around concrete impact."),
        _q("GN_9", "Digital & Excel Literacy", "Basic", "Which spreadsheet function adds all numbers in cells B2 through B10?", ["=SUM(B2:B10)", "=COUNT(B2:B10)", "=MAX(B2:B10)", "=LEFT(B2:B10)"], "=SUM(B2:B10)", "SUM adds numeric values in the specified range."),
        _q("GN_10", "Digital & Excel Literacy", "Intermediate", "Why should important college or project documents be backed up using version control or cloud storage?", ["To prevent data loss and track revisions safely", "To slow down file access", "To double file size", "To remove formatting"], "To prevent data loss and track revisions safely", "Cloud/Git backups protect work and preserve revision history."),
        _q("GN_11", "Problem Solving", "Basic", "When facing a large complex assignment, what is the best first step?", ["Break it down into smaller measurable milestones and prioritize critical tasks", "Wait until the final hour", "Ignore unclear requirements", "Skip planning completely"], "Break it down into smaller measurable milestones and prioritize critical tasks", "Decomposition reduces errors and clarifies dependencies."),
        _q("GN_12", "Problem Solving", "Intermediate", "A team notices customer complaints spiked this week. What is the strongest analytical step?", ["Categorize complaints by issue type and product to find the top root cause", "Delete half the complaints", "Guess the cause without checking records", "Change the report font"], "Categorize complaints by issue type and product to find the top root cause", "Segmenting data isolates root causes accurately."),
        _q("GN_13", "Problem Solving", "Advanced", "Two solutions solve a problem equally well: Solution A takes 2 hours manually weekly; Solution B takes 5 hours to automate once. Over 6 months (26 weeks), which saves more time?", ["Solution B (saves ~47 hours)", "Solution A", "Both take equal time", "Neither saves time"], "Solution B (saves ~47 hours)", "A = 52 hrs; B = 5 hrs -> saves 47 hrs."),
        _q("GN_14", "Analytical Thinking", "Basic", "If a bar chart's y-axis starts at 95 instead of 0 for percentages between 96% and 98%, what risk does it create?", ["It visually exaggerates small differences", "It hides the title", "It deletes data rows", "It converts bars to lines"], "It visually exaggerates small differences", "Truncated bar axes distort visual magnitude."),
        _q("GN_15", "Analytical Thinking", "Intermediate", "Average of 5 test scores is 72. If four scores are 70, 75, 65, and 80, what is the fifth score?", ["70", "72", "68", "75"], "70", "Total = 5*72 = 360; 360 - (70+75+65+80) = 70."),
        _q("GN_16", "Workplace Ethics", "Basic", "If you are unsure about a deadline or requirement assigned by a mentor, you should:", ["Ask clarifying questions early and confirm expectations", "Stay silent and guess", "Miss the deadline without informing anyone", "Copy someone else's work"], "Ask clarifying questions early and confirm expectations", "Proactive clarification prevents wasted effort."),
        _q("GN_17", "Workplace Ethics", "Intermediate", "What does data privacy compliance require when handling student or customer records?", ["Share personal details only on authorized need-to-know channels", "Post raw emails publicly", "Store passwords in shared spreadsheets", "Email datasets to personal social accounts"], "Share personal details only on authorized need-to-know channels", "Protecting PII is essential in every workplace."),
        _q("GN_18", "Project Planning", "Basic", "In a project team, what is the purpose of a milestone checklist?", ["To track completed deliverables, owners, and upcoming deadlines", "To replace the final product", "To avoid teamwork", "To increase scope unnecessarily"], "To track completed deliverables, owners, and upcoming deadlines", "Milestones keep teams aligned and accountable."),
        _q("GN_19", "Project Planning", "Intermediate", "What is 'scope creep' in a project?", ["Uncontrolled expansion of project requirements without adjusting time or resources", "Finishing a project ahead of schedule", "Fixing minor typos", "Writing documentation"], "Uncontrolled expansion of project requirements without adjusting time or resources", "Scope creep threatens timelines and quality."),
        _q("GN_20", "Project Planning", "Advanced", "A project has 4 sequential tasks taking 3, 5, 2, and 4 days. What is the minimum total completion time?", ["10 days", "14 days", "12 days", "9 days"], "14 days", "Sequential tasks sum to 3 + 5 + 2 + 4 = 14 days."),
    ],
}


def detect_department_track(student: dict[str, Any] | None) -> tuple[str, str, bool]:
    """Map student's department/degree/branch/subjects to the matching 20-MCQ track."""
    if not student:
        return "General", "General Career & Aptitude Assessment (General)", True

    dept = str(student.get("department") or "").strip()
    if dept in DEPARTMENT_QUESTIONS and dept != "General":
        return dept, f"{dept} Assessment", False

    blob = " ".join(
        [
            dept,
            str(student.get("degree") or ""),
            str(student.get("branch") or ""),
            str(student.get("specialization") or ""),
            str(student.get("subjects_studied") or ""),
        ]
    ).lower()

    def _has_any(patterns: tuple[str, ...]) -> bool:
        return any(re.search(rf"\b{re.escape(p)}\b", blob) for p in patterns)

    if _has_any(("computer", "it", "information tech", "information technology", "software", "bca", "mca", "ai", "data science", "cse")):
        return "IT / Computer Science", "IT / Computer Science Assessment", False
    if _has_any(("mechanical", "mechatronics", "automobile", "production", "thermal")):
        return "Mechanical Engineering", "Mechanical Engineering Assessment", False
    if _has_any(("electrical", "eee", "ece", "electronics", "power system", "power systems", "circuit", "circuits")):
        return "Electrical Engineering", "Electrical Engineering Assessment", False
    if _has_any(("civil", "structural", "construction", "geotech", "geotechnical", "surveying")):
        return "Civil Engineering", "Civil Engineering Assessment", False
    if _has_any(("commerce", "b.com", "m.com", "bcom", "mcom", "bba", "mba", "accounting", "finance", "business", "management", "economics")):
        return "Commerce & Management", "Commerce & Management Assessment", False
    if _has_any(("b.sc", "m.sc", "bsc", "msc", "science", "physics", "chemistry", "mathematics", "statistics", "biology", "biotech")):
        return "Science", "Science Assessment", False

    return "General", "General Career & Aptitude Assessment (General Fallback)", True


def get_questions_for_student(student: dict[str, Any] | None) -> tuple[str, str, bool, list[dict[str, Any]]]:
    """Return (track_key, track_label, is_general_fallback, 20_questions)."""
    track_key, track_label, is_general = detect_department_track(student)
    return track_key, track_label, is_general, DEPARTMENT_QUESTIONS[track_key]


def evaluate_department_assessment(
    questions: list[dict[str, Any]],
    answers_by_id: dict[str, str | None],
    track_key: str,
) -> dict[str, Any]:
    """Score a 20-question department assessment strictly from actual submitted answers."""
    subjects_order: list[str] = []
    buckets: dict[str, dict[str, int]] = {}
    question_results: list[dict[str, Any]] = []
    correct_count = 0

    for q in questions:
        subj = q["skill"]
        if subj not in buckets:
            buckets[subj] = {"correct": 0, "total": 0}
            subjects_order.append(subj)

        selected = answers_by_id.get(q["id"])
        is_correct = selected is not None and selected == q["answer"]
        if is_correct:
            correct_count += 1
            buckets[subj]["correct"] += 1
        buckets[subj]["total"] += 1

        question_results.append(
            {
                "question_id": q["id"],
                "skill": subj,
                "difficulty": q["difficulty"],
                "question": q["question"],
                "selected_option": selected,
                "correct_option": q["answer"],
                "is_correct": is_correct,
                "explanation": q["explanation"],
            }
        )

    total_q = len(questions)
    incorrect_count = total_q - correct_count
    percentage = round((correct_count / total_q) * 100, 1) if total_q else 0.0

    if percentage >= 85.0:
        perf_level = "Advanced"
    elif percentage >= 70.0:
        perf_level = "Proficient"
    elif percentage >= 50.0:
        perf_level = "Developing"
    else:
        perf_level = "Foundational"

    skill_scores: list[dict[str, Any]] = []
    for subj in subjects_order:
        c = buckets[subj]["correct"]
        t = buckets[subj]["total"]
        pct = round((c / t) * 100, 1) if t else 0.0
        skill_scores.append(
            {
                "skill": subj,
                "correct": c,
                "total": t,
                "percentage": pct,
                "rating_5": round((c / t) * 5, 2) if t else 0.0,
            }
        )

    sorted_desc = sorted(skill_scores, key=lambda s: (-s["percentage"], s["skill"]))
    sorted_asc = sorted(skill_scores, key=lambda s: (s["percentage"], s["skill"]))
    max_pct = sorted_desc[0]["percentage"] if sorted_desc else 0.0
    min_pct = sorted_asc[0]["percentage"] if sorted_asc else 0.0

    return {
        "department_track": track_key,
        "total_score": correct_count,
        "total_questions": total_q,
        "percentage": percentage,
        "correct_count": correct_count,
        "incorrect_count": incorrect_count,
        "performance_level": perf_level,
        "skill_scores": skill_scores,
        "strongest_skills": [s["skill"] for s in sorted_desc if s["percentage"] == max_pct],
        "weakest_skills": [s["skill"] for s in sorted_asc if s["percentage"] == min_pct],
        "question_results": question_results,
    }


# ------------------------------------------------------------------------------
# Multi-Department Career Catalog & Skill Gap Market Benchmarks
# ------------------------------------------------------------------------------

MULTI_DEPT_CAREERS: dict[str, dict[str, Any]] = {
    "Software Developer": {
        "departments": ["IT / Computer Science"],
        "interest_area": "Software & IT",
        "explanation": "Designs, builds, and tests software applications, APIs, and backend systems.",
        "qualifications": "B.Tech / B.E. (CS/IT), BCA, MCA, or B.Sc. CS/IT.",
        "industries": "IT Services, SaaS Product Companies, FinTech, E-Commerce",
        "required_skills": ["Programming", "Data Structures", "DBMS & SQL", "Software Engineering", "Web Development", "Communication"],
        "subject_weights": {"Programming": 80, "Data Structures": 75, "DBMS & SQL": 70, "Software Engineering": 70, "Aptitude & Math": 65},
    },
    "Data Analyst": {
        "departments": ["IT / Computer Science", "Commerce & Management", "Science", "General"],
        "interest_area": "Data & Analytics",
        "explanation": "Cleans datasets, writes queries, builds KPI dashboards, and translates metrics into decisions.",
        "qualifications": "Graduate in CS/IT, Statistics, Mathematics, Engineering, Commerce, or Economics.",
        "industries": "Analytics Consulting, Banking, E-Commerce, Healthcare, Retail",
        "required_skills": ["SQL", "Excel", "Data Analysis", "Power BI", "Python", "Statistics", "Communication"],
        "subject_weights": {"DBMS & SQL": 75, "Excel": 75, "Business Analytics": 75, "Statistics & Probability": 70, "Data Interpretation": 75, "Programming": 65, "Aptitude & Math": 65, "Aptitude & Reasoning": 65},
    },
    "Business Analyst": {
        "departments": ["Commerce & Management", "IT / Computer Science", "General"],
        "interest_area": "Business, Operations & HR",
        "explanation": "Bridges business stakeholders and technical teams via KPI reporting, requirements, and process analysis.",
        "qualifications": "BBA, MBA, B.Com, B.Tech / B.E., or Analytics graduates.",
        "industries": "Consulting, BFSI, IT Services, Retail & Operations",
        "required_skills": ["Excel", "Business Analytics", "SQL", "Communication", "Business Management", "Problem Solving"],
        "subject_weights": {"Business Management": 75, "Excel": 75, "Business Analytics": 75, "Communication & Ethics": 75, "DBMS & SQL": 65, "Problem Solving": 70},
    },
    "Mechanical Design Engineer": {
        "departments": ["Mechanical Engineering"],
        "interest_area": "Core Mechanical / Manufacturing",
        "explanation": "Designs mechanical components, assemblies, and CAD models meeting strength and safety specs.",
        "qualifications": "B.Tech / B.E. or Diploma in Mechanical / Automobile / Production Engineering.",
        "industries": "Automotive, Industrial Machinery, Aerospace, Robotics, EPC",
        "required_skills": ["Machine Design", "CAD/CAM", "Engineering Mechanics", "Manufacturing", "Core Mechanical", "Mathematics & Aptitude"],
        "subject_weights": {"Machine Design": 80, "CAD/CAM": 75, "Engineering Mechanics": 75, "Manufacturing": 70, "Core Mechanical": 70},
    },
    "Production & Manufacturing Engineer": {
        "departments": ["Mechanical Engineering"],
        "interest_area": "Core Mechanical / Manufacturing",
        "explanation": "Optimizes shop-floor production processes, tooling, quality control, and lean workflows.",
        "qualifications": "B.Tech / B.E. or Diploma in Mechanical / Production Engineering.",
        "industries": "Manufacturing Plants, Automotive OEMs, Heavy Engineering, FMCG",
        "required_skills": ["Manufacturing", "CAD/CAM", "Thermodynamics", "Fluid Mechanics", "Problem Solving", "Communication"],
        "subject_weights": {"Manufacturing": 80, "Thermodynamics": 70, "Fluid Mechanics": 70, "CAD/CAM": 70, "Mathematics & Aptitude": 65},
    },
    "Electrical Engineer": {
        "departments": ["Electrical Engineering"],
        "interest_area": "Core Electrical / Power & Automation",
        "explanation": "Designs, tests, and maintains electrical machines, switchgear, circuits, and industrial power distribution.",
        "qualifications": "B.Tech / B.E. or Diploma in Electrical / EEE / ECE.",
        "industries": "Power Utilities, EPC Contracting, Automation, EV & Energy, Manufacturing",
        "required_skills": ["Circuit Theory", "Electrical Machines", "Power Systems", "Electrical Measurements", "Power Electronics", "Mathematics & Aptitude"],
        "subject_weights": {"Circuit Theory": 75, "Electrical Machines": 75, "Power Systems": 75, "Electrical Measurements": 70, "Power Electronics": 70},
    },
    "Control & Automation Engineer": {
        "departments": ["Electrical Engineering", "Mechanical Engineering"],
        "interest_area": "Core Electrical / Power & Automation",
        "explanation": "Develops PLC/SCADA feedback control loops, instrumentation, and industrial automation systems.",
        "qualifications": "B.Tech / B.E. in Electrical, Electronics, Instrumentation, or Mechatronics.",
        "industries": "Industrial Automation, Energy, Robotics, Process Plants",
        "required_skills": ["Control Systems", "Power Electronics", "Core Electronics", "Electrical Measurements", "Problem Solving"],
        "subject_weights": {"Control Systems": 80, "Power Electronics": 75, "Core Electronics": 75, "Electrical Measurements": 70},
    },
    "Civil Engineer": {
        "departments": ["Civil Engineering"],
        "interest_area": "Core Civil / Infrastructure",
        "explanation": "Plans, surveys, executes, and supervises residential, commercial, and infrastructure construction projects.",
        "qualifications": "B.Tech / B.E. or Diploma in Civil Engineering.",
        "industries": "Infrastructure, Real Estate, Metro & Highways, Smart Cities, EPC Firms",
        "required_skills": ["Structural Engineering", "Surveying", "Building Materials", "Concrete Technology", "Construction Management", "Geotechnical Engineering"],
        "subject_weights": {"Structural Engineering": 75, "Concrete Technology": 75, "Construction Management": 75, "Surveying": 70, "Geotechnical Engineering": 70},
    },
    "Structural & Site Engineer": {
        "departments": ["Civil Engineering"],
        "interest_area": "Core Civil / Infrastructure",
        "explanation": "Performs load analysis, quality checks on concrete/materials, and site execution scheduling.",
        "qualifications": "B.Tech / B.E. (Civil) or M.Tech (Structural Engineering).",
        "industries": "Structural Design Consultancies, Construction Contractors, Public Works",
        "required_skills": ["Structural Engineering", "Concrete Technology", "Building Materials", "Geotechnical Engineering", "Hydraulics & Environment"],
        "subject_weights": {"Structural Engineering": 80, "Concrete Technology": 80, "Building Materials": 75, "Geotechnical Engineering": 70},
    },
    "Accountant": {
        "departments": ["Commerce & Management"],
        "interest_area": "Finance, Accounting & Banking",
        "explanation": "Manages ledgers, GST/tax compliance, financial statements, reconciliations, and audit preparation.",
        "qualifications": "B.Com, M.Com, BBA (Finance), or MBA (Finance).",
        "industries": "Accounting Firms, Corporates, Banking, Consulting, MSMEs",
        "required_skills": ["Accounting", "Excel", "Finance", "Communication & Ethics", "Aptitude & Reasoning"],
        "subject_weights": {"Accounting": 80, "Excel": 75, "Finance": 70, "Communication & Ethics": 70},
    },
    "Financial Analyst": {
        "departments": ["Commerce & Management", "Science"],
        "interest_area": "Finance, Accounting & Banking",
        "explanation": "Evaluates budgets, cash flows, working capital, and investment ROI to guide business decisions.",
        "qualifications": "B.Com, BBA, MBA (Finance), Economics, or Quantitative graduates.",
        "industries": "Corporate Finance, Investment Banking, FinTech, Insurance, Consulting",
        "required_skills": ["Finance", "Accounting", "Excel", "Economics", "Business Analytics", "Aptitude & Reasoning"],
        "subject_weights": {"Finance": 80, "Accounting": 75, "Excel": 75, "Economics": 70, "Business Analytics": 70},
    },
    "HR Executive": {
        "departments": ["Commerce & Management", "General"],
        "interest_area": "Business, Operations & HR",
        "explanation": "Supports talent acquisition, onboarding, employee engagement, and HR operations.",
        "qualifications": "BBA, MBA (HR), B.Com, or Any Graduate with strong communication.",
        "industries": "IT Services, Corporates, Startups, Staffing & Consulting",
        "required_skills": ["Communication", "Business Management", "Excel", "Workplace Ethics", "Project Planning"],
        "subject_weights": {"Communication & Ethics": 80, "Business Management": 75, "Communication": 80, "Workplace Ethics": 75},
    },
    "Digital Marketing Executive": {
        "departments": ["Commerce & Management", "General", "IT / Computer Science"],
        "interest_area": "Digital Marketing & Growth",
        "explanation": "Runs SEO, social campaigns, content funnels, and campaign performance analytics.",
        "qualifications": "Any Graduate (BBA, B.Com, BA, BCA, B.Tech) with analytics & marketing skills.",
        "industries": "D2C Startups, Digital Agencies, E-Commerce, SaaS, Media",
        "required_skills": ["Communication", "Business Analytics", "Excel", "Analytical Thinking", "Web Development"],
        "subject_weights": {"Business Analytics": 70, "Communication & Ethics": 75, "Communication": 75, "Analytical Thinking": 70, "Excel": 65},
    },
    "Research & Lab Analyst": {
        "departments": ["Science"],
        "interest_area": "Science, Research & Quality",
        "explanation": "Conducts experiments, quality testing, statistical validation, and scientific data reporting.",
        "qualifications": "B.Sc. or M.Sc. in Physics, Chemistry, Biology, Mathematics, or Statistics.",
        "industries": "Pharma & Biotech, R&D Labs, Quality Assurance, Chemical & Food Testing",
        "required_skills": ["Research Methodology", "Subject Fundamentals", "Statistics & Probability", "Scientific Computing", "Data Interpretation"],
        "subject_weights": {"Research Methodology": 80, "Subject Fundamentals": 75, "Statistics & Probability": 75, "Data Interpretation": 75, "Analytical Reasoning": 70},
    },
}

SKILL_IMPROVEMENT_GUIDE: dict[str, dict[str, str]] = {
    "Programming": {
        "meaning": "Writing clean, bug-free logic using functions, data structures, and OOP.",
        "why": "Core foundation for all software, automation, and technical problem-solving roles.",
        "topics": "Control flow, collections (list/dict/set), OOP, file I/O, exception handling.",
        "practice": "Solve 15 coding problems and write 2 small CLI scripts with unit checks.",
        "project": "Build a CLI student record or CSV processor in Python or Java.",
        "resource": "Official Python Docs / Java Tutorials / HackerRank",
    },
    "DBMS & SQL": {
        "meaning": "Designing normalized relational tables and querying data with SQL.",
        "why": "Essential across software, analytics, and enterprise database engineering.",
        "topics": "Normal forms (1NF–3NF), JOINs, GROUP BY/HAVING, subqueries, window functions.",
        "practice": "Practice 15 multi-table SQL queries on SQLite/PostgreSQL.",
        "project": "Design a 4-table college/inventory database with analytical views.",
        "resource": "Mode SQL Tutorial / W3Schools SQL / SQLZoo",
    },
    "SQL": {
        "meaning": "Structured Query Language for extracting, filtering, and aggregating relational data.",
        "why": "Most widely tested skill for Data Analyst, Business Analyst, and Developer roles.",
        "topics": "INNER/LEFT JOINs, GROUP BY/HAVING, CTEs, CASE, window functions.",
        "practice": "Write 15 analytical queries on real sales or survey tables.",
        "project": "Publish a SQL exploratory analysis script on GitHub.",
        "resource": "Mode SQL Tutorial / StrataScratch Free SQL",
    },
    "Excel": {
        "meaning": "Spreadsheet modeling, lookups, PivotTables, and business reporting.",
        "why": "Used daily across commerce, operations, consulting, and analytics teams.",
        "topics": "PivotTables, XLOOKUP/VLOOKUP, INDEX-MATCH, conditional formulas, charts.",
        "practice": "Summarize a 1,000-row transaction sheet with PivotTables and slicers.",
        "project": "Create an automated monthly sales & expense tracker workbook.",
        "resource": "Microsoft Excel Training / ExcelIsFun",
    },
    "Power BI": {
        "meaning": "Connecting, cleaning, modeling, and visualizing business data interactively.",
        "why": "Top BI tool requested for analyst and reporting roles in India.",
        "topics": "Power Query ETL, Star Schema relationships, DAX measures, slicers.",
        "practice": "Build a 2-page interactive dashboard with 5 custom DAX KPIs.",
        "project": "Sales or HR attrition KPI dashboard in Power BI Desktop.",
        "resource": "Microsoft Learn Power BI Analyst Path",
    },
    "Python": {
        "meaning": "General-purpose programming used heavily in automation, backend, and data analysis.",
        "why": "Bridges software engineering, data manipulation, and machine learning.",
        "topics": "Data structures, functions, pandas/numpy, clean scripting.",
        "practice": "Clean a messy CSV dataset using pandas and output summary stats.",
        "project": "Automated data-cleaning & visualization notebook in Python.",
        "resource": "Python.org Docs / Kaggle Pandas Course",
    },
    "Statistics": {
        "meaning": "Summarizing uncertainty, distributions, correlation, and hypothesis tests.",
        "why": "Prevents misleading conclusions in analytics, finance, and scientific research.",
        "topics": "Mean vs median, standard deviation, probability, p-values, regression.",
        "practice": "Run a hypothesis test and interpret correlation vs causation on real data.",
        "project": "A/B test or survey comparison analysis report.",
        "resource": "StatQuest / Khan Academy Statistics",
    },
    "Communication": {
        "meaning": "Explaining technical or business findings clearly in writing and speech.",
        "why": "Critical for interviews, stakeholder updates, and client-facing roles.",
        "topics": "Structured emails, STAR interview answers, executive slide summaries.",
        "practice": "Present one project in 3 minutes using a 4-slide structure.",
        "project": "Write clear READMEs and 1-page summaries for your projects.",
        "resource": "STAR Method Guides / Toastmasters / Coursera Business Writing",
    },
    "Machine Design": {
        "meaning": "Selecting materials, safety factors, shafts, gears, and bearings under load.",
        "why": "Core competency for mechanical R&D, automotive, and product design teams.",
        "topics": "Failure theories, Factor of Safety, fatigue loading, shaft/key/gear design.",
        "practice": "Calculate shaft diameter and key dimensions for a 10 kW drive.",
        "project": "Design & document a two-stage gearbox assembly.",
        "resource": "NPTEL Design of Machine Elements",
    },
    "CAD/CAM": {
        "meaning": "3D parametric modeling, engineering drawings, and CNC toolpath generation.",
        "why": "Required in almost every mechanical design and manufacturing vacancy.",
        "topics": "Part modeling, assemblies, GD&T tolerances, G-code/M-code basics.",
        "practice": "Model 5 mechanical brackets/gears with orthographic drawings and tolerances.",
        "project": "Create a complete 3D CAD assembly and CNC machining plan.",
        "resource": "NPTEL CAD/CAM / Autodesk Free Student Tutorials",
    },
    "Structural Engineering": {
        "meaning": "Analyzing beams, columns, trusses, and RCC members under dead/live/wind loads.",
        "why": "Essential for civil design consultancies and safe site execution.",
        "topics": "Bending moment & shear force, limit state design (IS 456), RCC detailing.",
        "practice": "Solve 10 SFD/BMD and singly reinforced beam design problems.",
        "project": "Design and check a G+2 residential building frame layout.",
        "resource": "NPTEL Design of Reinforced Concrete Structures",
    },
    "Concrete Technology": {
        "meaning": "Mix proportioning, workability testing, curing, and durability control.",
        "why": "Directly determines site quality and structural safety on civil projects.",
        "topics": "M20–M40 mix design, w/c ratio, slump test, cube crushing strength, curing.",
        "practice": "Perform an IS 10262 concrete mix proportion calculation.",
        "project": "Prepare a site concrete QA checklist and mix design sheet.",
        "resource": "NPTEL Concrete Technology",
    },
    "Circuit Theory": {
        "meaning": "Analyzing DC/AC networks using Kirchhoff's laws, phasors, and network theorems.",
        "why": "Foundation for all electrical, electronics, and power engineering roles.",
        "topics": "KVL/KCL, Thevenin/Norton, AC impedance, resonance, 3-phase power.",
        "practice": "Solve 15 nodal/mesh and Thevenin equivalent circuit problems.",
        "project": "Simulate a 3-phase RLC network in LTspice or MATLAB/Simulink.",
        "resource": "NPTEL Basic Electrical Circuits",
    },
    "Power Systems": {
        "meaning": "Generation, high-voltage transmission, fault protection, and grid stability.",
        "why": "Core requirement for utilities, substations, and energy companies.",
        "topics": "Per-unit system, transmission losses, switchgear, relays & circuit breakers.",
        "practice": "Compute line loss reduction when stepping transmission voltage up.",
        "project": "Single-line diagram and protection scheme report for a 33/11 kV substation.",
        "resource": "NPTEL Power System Analysis",
    },
    "Accounting": {
        "meaning": "Recording transactions, reconciling ledgers, and preparing compliant financial statements.",
        "why": "Core requirement for accounting, audit, taxation, and finance roles.",
        "topics": "Double-entry bookkeeping, accrual basis, P&L, Balance Sheet, Cash Flow, GST.",
        "practice": "Prepare a complete Trial Balance -> P&L -> Balance Sheet from sample vouchers.",
        "project": "Maintain a mock monthly company ledger and GST reconciliation in Excel/Tally.",
        "resource": "ICAI Learning Materials / Corporate Finance Institute Free Guides",
    },
    "Finance": {
        "meaning": "Evaluating liquidity, working capital, valuation, and capital budgeting decisions.",
        "why": "Essential for Financial Analyst, Corporate Finance, and Banking positions.",
        "topics": "Ratio analysis, working capital, TVM, NPV, IRR, ROI.",
        "practice": "Analyze 3 public companies' annual reports for liquidity and profitability ratios.",
        "project": "Build a 3-statement financial forecast & NPV model in Excel.",
        "resource": "NPTEL Financial Management / CFI Free Courses",
    },
}


def _get_student_skill_lookup(
    student: dict[str, Any] | None,
    assessment: dict[str, Any] | None,
    manual_skills: list[dict[str, Any]],
    projects: list[dict[str, Any]],
    certificates: list[dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    """Build a unified skill status map distinguishing Assessed, Manually Added, and Not Assessed."""
    lookup: dict[str, dict[str, Any]] = {}

    if assessment:
        for s in assessment.get("skill_scores", []):
            pct = float(s["percentage"])
            lookup[s["skill"].lower()] = {
                "name": s["skill"],
                "source": "Assessed",
                "percentage": pct,
                "level_label": "Good" if pct >= 70 else ("Basic" if pct >= 50 else "Needs Improvement"),
            }

    for ms in manual_skills:
        k = ms["skill_name"].strip().lower()
        if k not in lookup:
            lookup[k] = {
                "name": ms["skill_name"].strip(),
                "source": "Manually Added",
                "percentage": None,
                "level_label": "Added by Student (Not Assessed)",
            }

    # Note technologies mentioned in projects/certificates as supplemental evidence
    proj_blob = " ".join(
        f"{p.get('title', '')} {p.get('technologies', '')} {p.get('description', '')}"
        for p in projects
    ).lower()
    cert_blob = " ".join(c.get("certificate_name", "") for c in certificates).lower()
    return {"map": lookup, "proj_blob": proj_blob, "cert_blob": cert_blob}


def _find_skill_evidence(
    skill_name: str,
    s_map: dict[str, dict[str, Any]],
    proj_blob: str,
    cert_blob: str,
) -> dict[str, Any] | None:
    """Match a skill/subject against assessed scores, manual profile skills, or portfolio evidence."""
    low = skill_name.lower()
    entry = s_map.get(low)
    if entry is None:
        for k, val in s_map.items():
            if low in k or k in low:
                entry = val
                break
    if entry is not None:
        return entry
    if low in proj_blob:
        return {"name": skill_name, "source": "Project", "percentage": None}
    if low in cert_blob:
        return {"name": skill_name, "source": "Certificate", "percentage": None}
    return None


def recommend_careers_for_student(
    *,
    student: dict[str, Any],
    assessment: dict[str, Any] | None,
    manual_skills: list[dict[str, Any]],
    projects: list[dict[str, Any]],
    certificates: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Rank careers across departments with transparent weighted scoring and genuine skill gaps."""
    track_key, _, _ = detect_department_track(student)
    interests = set(student.get("career_preferences") or [])
    subjects_blob = str(student.get("subjects_studied") or "").lower()
    skill_ctx = _get_student_skill_lookup(student, assessment, manual_skills, projects, certificates)
    s_map = skill_ctx["map"]
    proj_blob = skill_ctx["proj_blob"]
    cert_blob = skill_ctx["cert_blob"]

    results: list[dict[str, Any]] = []
    for role_name, spec in MULTI_DEPT_CAREERS.items():
        dept_match = track_key in spec["departments"]
        interest_match = (spec["interest_area"] in interests) or (role_name in interests)

        # 1. Academic Relevance (25 pts max)
        subj_overlap = sum(
            1 for sk in spec["required_skills"]
            if sk.lower() in subjects_blob or any(tok in subjects_blob for tok in sk.lower().split() if len(tok) > 3)
        )
        academic_pts = (15.0 if dept_match else 0.0) + min((subj_overlap / max(len(spec["required_skills"]), 1)) * 15.0, 10.0)

        # 2. Assessment Performance (40 pts max) — strictly from actual submitted answers
        subj_weights: dict[str, int] = spec["subject_weights"]
        subj_ratios: list[float] = []
        matched_skills: list[str] = []
        improve_skills: list[str] = []
        seen_matched: set[str] = set()
        seen_improve: set[str] = set()

        for subj, req_pct in subj_weights.items():
            ev = _find_skill_evidence(subj, s_map, proj_blob, cert_blob)
            if ev and ev.get("source") == "Assessed" and ev.get("percentage") is not None:
                pct = float(ev["percentage"])
                subj_ratios.append(min(pct / req_pct, 1.0))
                if pct >= req_pct or pct >= 70.0:
                    matched_skills.append(f"{subj} ({pct:.0f}%)")
                    seen_matched.add(subj.lower())
                else:
                    improve_skills.append(f"{subj} ({pct:.0f}% vs {req_pct}% target)")
                    seen_improve.add(subj.lower())

        assessment_pts = round((sum(subj_ratios) / len(subj_ratios)) * 40.0, 1) if subj_ratios else 0.0

        # 3. Technical & Added Skills across required_skills (15 pts max)
        req_covered = 0
        for req_sk in spec["required_skills"]:
            low = req_sk.lower()
            already_matched = any(low in m or m in low for m in seen_matched)
            already_improve = any(low in i or i in low for i in seen_improve)
            ev = _find_skill_evidence(req_sk, s_map, proj_blob, cert_blob)

            if already_matched:
                req_covered += 1
            elif ev is not None:
                src = ev["source"]
                if src == "Assessed" and ev.get("percentage") is not None:
                    pct = float(ev["percentage"])
                    if pct >= 60.0:
                        matched_skills.append(f"{req_sk} ({pct:.0f}%)")
                        seen_matched.add(low)
                        req_covered += 1
                    elif not already_improve:
                        improve_skills.append(f"{req_sk} ({pct:.0f}%)")
                        seen_improve.add(low)
                elif src == "Manually Added":
                    matched_skills.append(f"{req_sk} (Profile Skill)")
                    seen_matched.add(low)
                    req_covered += 1
                elif src in ("Project", "Certificate"):
                    matched_skills.append(f"{req_sk} ({src})")
                    seen_matched.add(low)
                    req_covered += 1
            elif not already_improve:
                improve_skills.append(req_sk)
                seen_improve.add(low)

        skill_pts = round((req_covered / max(len(spec["required_skills"]), 1)) * 15.0, 1)

        # 4. Practical Projects & Certificates (10 pts max)
        relevant_projs = sum(
            1 for p in projects
            if any(sk.lower() in f"{p.get('title', '')} {p.get('technologies', '')} {p.get('description', '')}".lower() for sk in spec["required_skills"])
        )
        relevant_certs = sum(
            1 for c in certificates
            if any(sk.lower() in f"{c.get('certificate_name', '')} {c.get('issuing_organization', '')}".lower() for sk in spec["required_skills"])
        )
        proj_pts = min(relevant_projs * 3.5 + (1.5 if projects and not relevant_projs else 0.0), 7.0)
        cert_pts = min(relevant_certs * 3.0 + (1.0 if certificates and not relevant_certs else 0.0), 3.0)
        portfolio_pts = round(proj_pts + cert_pts, 1)

        # 5. Career Preferences (10 pts max)
        pref_pts = 10.0 if interest_match else 0.0

        raw_total = round(academic_pts + assessment_pts + skill_pts + portfolio_pts + pref_pts, 1)
        suitability_pct = min(raw_total, 100.0)

        if assessment is not None:
            data_status = "Verified"
        elif req_covered >= 2 or projects:
            data_status = "Partial (Skills Only)"
        else:
            data_status = "Assessment Incomplete"

        # Genuine skill gaps only (avoid dumping all required skills when assessment isn't even done)
        if not assessment and not matched_skills:
            genuine_gaps = spec["required_skills"][:3]
        else:
            genuine_gaps = improve_skills[:5]

        # Cross-department gating: do NOT push unrelated cross-department roles without real skill/interest evidence
        cross_eligible = dept_match or ((interest_match or req_covered >= 2) and suitability_pct >= 30.0)

        reasons: list[str] = []
        if dept_match:
            reasons.append(f"matches your {track_key} education")
        if subj_ratios:
            avg_subj = round((sum(subj_ratios) / len(subj_ratios)) * 100, 0)
            reasons.append(f"{avg_subj:.0f}% alignment on assessed core subjects")
        if matched_skills:
            top_m = ", ".join(m.split(" (")[0] for m in matched_skills[:3])
            reasons.append(f"supported by your skills in {top_m}")
        if interest_match:
            reasons.append(f"aligns with your selected interest in {spec['interest_area']}")
        if not reasons:
            reasons.append("relevant entry path once core role skills are demonstrated")

        results.append(
            {
                "role": role_name,
                "suitability_pct": suitability_pct,
                "data_status": data_status,
                "dept_match": dept_match,
                "cross_eligible": cross_eligible,
                "interest_match": interest_match,
                "explanation": spec["explanation"],
                "why_suits": f"Suited for you because it {'; '.join(reasons)}.",
                "qualifications": spec["qualifications"],
                "required_skills": spec["required_skills"],
                "matching_skills": matched_skills,
                "skills_to_improve": genuine_gaps,
                "industries": spec["industries"],
                "score_breakdown": {
                    "Academic Relevance (25)": round(academic_pts, 1),
                    "Assessment Performance (40)": assessment_pts,
                    "Technical & Added Skills (15)": skill_pts,
                    "Projects & Certificates (10)": portfolio_pts,
                    "Career Preferences (10)": pref_pts,
                },
            }
        )

    results.sort(key=lambda r: (-int(r["dept_match"]), -r["suitability_pct"], r["role"]))
    return results


def compute_general_skill_gap(
    target_role: str,
    *,
    student: dict[str, Any] | None,
    assessment: dict[str, Any] | None,
    manual_skills: list[dict[str, Any]],
    projects: list[dict[str, Any]],
    certificates: list[dict[str, Any]],
) -> dict[str, Any]:
    """Build simple comparison rows & improvement guides for any selected career role."""
    spec = MULTI_DEPT_CAREERS.get(target_role, MULTI_DEPT_CAREERS["Data Analyst"])
    skill_ctx = _get_student_skill_lookup(student, assessment, manual_skills, projects, certificates)
    s_map = skill_ctx["map"]
    proj_blob = skill_ctx["proj_blob"]
    cert_blob = skill_ctx["cert_blob"]

    comparison_rows: list[dict[str, Any]] = []
    missing_skills: list[dict[str, Any]] = []

    for req_sk in spec["required_skills"]:
        low = req_sk.lower()
        entry = s_map.get(low)
        # Also match partial subject names (e.g. SQL -> DBMS & SQL)
        if entry is None:
            for k, val in s_map.items():
                if low in k or k in low:
                    entry = val
                    break

        if entry and entry["source"] == "Assessed":
            pct = float(entry["percentage"])
            if pct >= 70.0:
                level_txt = f"Good ({pct:.0f}%)"
                source_txt = "Assessed"
                rec_txt = f"Strong foundation — apply {req_sk} in real projects"
                needs_work = False
            elif pct >= 50.0:
                level_txt = f"Basic ({pct:.0f}%)"
                source_txt = "Assessed"
                rec_txt = SKILL_IMPROVEMENT_GUIDE.get(req_sk, {}).get("practice", f"Practice intermediate {req_sk}")
                needs_work = True
            else:
                level_txt = f"Needs Improvement ({pct:.0f}%)"
                source_txt = "Assessed"
                rec_txt = SKILL_IMPROVEMENT_GUIDE.get(req_sk, {}).get("topics", f"Build core fundamentals in {req_sk}")
                needs_work = True
        elif entry and entry["source"] == "Manually Added":
            level_txt = "Added (Not Assessed)"
            source_txt = "Manually Added"
            rec_txt = f"Self-reported skill — build a practical project to prove {req_sk}"
            needs_work = False
        elif low in proj_blob or low in cert_blob:
            level_txt = "Evidenced in Project/Cert"
            source_txt = "Portfolio Evidence"
            rec_txt = f"Keep building hands-on depth in {req_sk}"
            needs_work = False
        else:
            level_txt = "Not Assessed"
            source_txt = "Not Assessed"
            rec_txt = SKILL_IMPROVEMENT_GUIDE.get(req_sk, {}).get("topics", f"Learn fundamentals of {req_sk}")
            needs_work = True

        comparison_rows.append(
            {
                "Required Skill": req_sk,
                "Student Level": level_txt,
                "Source": source_txt,
                "Recommendation": rec_txt,
            }
        )

        if needs_work:
            guide = SKILL_IMPROVEMENT_GUIDE.get(
                req_sk,
                {
                    "meaning": f"Core competency in {req_sk} required for {target_role} responsibilities.",
                    "why": f"Employers hiring for {target_role} expect practical working knowledge of {req_sk}.",
                    "topics": f"Core concepts, terminology, and applied workflows in {req_sk}.",
                    "practice": f"Complete 5–10 structured practice exercises in {req_sk}.",
                    "project": f"Create a mini portfolio artifact demonstrating {req_sk}.",
                    "resource": "NPTEL / Coursera / Official Documentation",
                },
            )
            missing_skills.append(
                {
                    "skill": req_sk,
                    "student_level": level_txt,
                    "source": source_txt,
                    **guide,
                }
            )

    return {
        "role": target_role,
        "spec": spec,
        "comparison_rows": comparison_rows,
        "missing_skills": missing_skills,
    }


def build_current_vs_required_rows(
    target_role: str,
    *,
    student: dict[str, Any] | None,
    assessment: dict[str, Any] | None,
    manual_skills: list[dict[str, Any]],
    projects: list[dict[str, Any]],
    certificates: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Compare current actual proficiency against target role benchmarks without inventing scores."""
    spec = MULTI_DEPT_CAREERS.get(target_role, MULTI_DEPT_CAREERS["Data Analyst"])
    skill_ctx = _get_student_skill_lookup(student, assessment, manual_skills, projects, certificates)
    s_map = skill_ctx["map"]
    proj_blob = skill_ctx["proj_blob"]
    cert_blob = skill_ctx["cert_blob"]

    weights: dict[str, int] = dict(spec.get("subject_weights") or {})
    ordered_skills: list[tuple[str, int]] = list(weights.items())
    seen = {k.lower() for k in weights}
    for req_sk in spec.get("required_skills", []):
        if req_sk.lower() not in seen:
            ordered_skills.append((req_sk, 70))
            seen.add(req_sk.lower())

    rows: list[dict[str, Any]] = []
    for sk_name, req_pct in ordered_skills:
        low = sk_name.lower()
        entry = s_map.get(low)
        if entry is None:
            for k, val in s_map.items():
                if low in k or k in low:
                    entry = val
                    break

        if entry and entry["source"] == "Assessed":
            current_pct = float(entry["percentage"])
            status = "Assessed"
            current_display = f"{current_pct:.0f}%"
        elif entry and entry["source"] == "Manually Added":
            current_pct = 0.0
            status = "Added (Not Assessed)"
            current_display = "Added (Not Assessed)"
        elif low in proj_blob or low in cert_blob:
            current_pct = 0.0
            status = "Portfolio Evidence"
            current_display = "Project / Cert Only"
        else:
            current_pct = 0.0
            status = "Not Assessed"
            current_display = "Not Assessed"

        gap_pct = round(max(float(req_pct) - current_pct, 0.0), 1)
        guide = SKILL_IMPROVEMENT_GUIDE.get(sk_name, {})
        if status == "Assessed" and gap_pct == 0.0:
            action = f"Meets {target_role} target — apply {sk_name} in a portfolio project."
        else:
            action = guide.get("topics") or guide.get("practice") or f"Build practical fluency in {sk_name} towards {req_pct}%."

        rows.append(
            {
                "skill": sk_name,
                "current_pct": current_pct,
                "required_pct": float(req_pct),
                "gap_pct": gap_pct,
                "status": status,
                "current_display": current_display,
                "action": action,
            }
        )

    rows.sort(key=lambda r: (-r["gap_pct"], r["skill"]))
    return rows


def _infer_project_category(title: str, tech: str, desc: str) -> str:
    blob = f"{title} {tech} {desc}".lower()
    if any(k in blob for k in ("power bi", "tableau", "data", "analytics", "pandas", "sql", "ml", "machine learning", "statistics")):
        return "Data & Analytics"
    if any(k in blob for k in ("cad", "solidworks", "autocad", "thermo", "mechanical", "plc", "matlab", "circuit", "structural", "staad", "civil")):
        return "Core Engineering"
    if any(k in blob for k in ("finance", "accounting", "tally", "gst", "marketing", "excel", "business", "hr")):
        return "Commerce & Management"
    if any(k in blob for k in ("web", "html", "css", "react", "django", "flask", "api", "python", "java", "software", "app")):
        return "Software & Web"
    return "Academic & Applied"


def analyze_project_portfolio(projects: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute technology, category, and link readiness stats strictly from saved student projects."""
    total = len(projects)
    with_github = sum(1 for p in projects if str(p.get("project_link") or "").strip())
    with_live = sum(1 for p in projects if str(p.get("live_link") or "").strip())

    tech_counts: dict[str, int] = {}
    category_counts: dict[str, int] = {}
    treemap_rows: list[dict[str, Any]] = []

    for p in projects:
        title = str(p.get("title") or "Untitled Project").strip()
        raw_tech = str(p.get("technologies") or "").strip()
        desc = str(p.get("description") or "").strip()
        cat = _infer_project_category(title, raw_tech, desc)
        category_counts[cat] = category_counts.get(cat, 0) + 1

        tags = [t.strip() for t in re.split(r"[,/|]+", raw_tech) if t.strip()]
        if not tags:
            tags = ["General / Unspecified"]
        for tag in tags:
            tech_counts[tag] = tech_counts.get(tag, 0) + 1
            treemap_rows.append(
                {
                    "category": cat,
                    "technology": tag,
                    "project": title,
                    "count": 1,
                }
            )

    sorted_techs = sorted(tech_counts.items(), key=lambda x: (-x[1], x[0]))
    sorted_cats = sorted(category_counts.items(), key=lambda x: (-x[1], x[0]))
    return {
        "total": total,
        "with_github": with_github,
        "with_live": with_live,
        "unique_tech_count": len([k for k in tech_counts if k != "General / Unspecified"]),
        "tech_counts": sorted_techs,
        "category_counts": sorted_cats,
        "treemap_rows": treemap_rows,
    }


def build_next_steps_recommendations(
    *,
    student: dict[str, Any],
    assessment: dict[str, Any] | None,
    best_career: dict[str, Any] | None,
    gap_rows: list[dict[str, Any]],
    projects: list[dict[str, Any]],
    certificates: list[dict[str, Any]],
) -> list[dict[str, str]]:
    """Generate personalized 'Your Next Steps' tied strictly to real student gaps and portfolio data."""
    steps: list[dict[str, str]] = []

    if not assessment:
        steps.append(
            {
                "priority": "Step 1 • Assessment",
                "title": "Complete Your 20-Question Department Assessment",
                "detail": "Take the Skill Assessment to unlock subject-level proficiency scores, skill gap comparisons, and tailored role rankings.",
            }
        )
    else:
        weak_assessed = [
            s for s in sorted(assessment.get("skill_scores", []), key=lambda x: x["percentage"])
            if float(s["percentage"]) < 70.0
        ]
        for s in weak_assessed[:2]:
            sk = s["skill"]
            guide = SKILL_IMPROVEMENT_GUIDE.get(sk, {})
            topic = guide.get("topics") or f"core concepts and practical exercises in {sk}"
            steps.append(
                {
                    "priority": f"Skill Focus • {s['percentage']:.0f}%",
                    "title": f"Improve {sk} Proficiency",
                    "detail": f"Your assessment score in {sk} is {s['percentage']:.0f}%. Focus on: {topic}",
                }
            )

    if best_career and gap_rows:
        missing_for_role = [r for r in gap_rows if r["gap_pct"] > 0]
        if missing_for_role:
            top_gap = missing_for_role[0]
            steps.append(
                {
                    "priority": f"Role Readiness • {best_career['role']}",
                    "title": f"Close Your {top_gap['skill']} Gap for {best_career['role']}",
                    "detail": f"Current: {top_gap['current_display']} vs Target {top_gap['required_pct']:.0f}%. Action: {top_gap['action']}",
                }
            )

    if not projects:
        role_hint = best_career["role"] if best_career else (student.get("department") or "your field")
        steps.append(
            {
                "priority": "Portfolio Evidence",
                "title": f"Complete and Add a Practical {role_hint} Project",
                "detail": "No saved projects found yet. Build 1 applied project demonstrating your target role skills and add its link in Student Profile.",
            }
        )
    else:
        no_links = [p for p in projects if not str(p.get("project_link") or "").strip() and not str(p.get("live_link") or "").strip()]
        if no_links:
            steps.append(
                {
                    "priority": "Recruiter Proof",
                    "title": "Attach GitHub or Live Demo Links to Projects",
                    "detail": f"{len(no_links)} saved project(s) lack a repository or live link. Add verifiable links in Student Profile so recruiters can inspect your work.",
                }
            )

    if not certificates:
        steps.append(
            {
                "priority": "Credentials",
                "title": "Add Verified Course or Skill Certificates",
                "detail": "Upload or link relevant NPTEL, university, or industry certificates in Student Profile to strengthen your report.",
            }
        )

    if not steps and best_career:
        steps.append(
            {
                "priority": "Job Applications",
                "title": f"Start Applying for {best_career['role']} Opportunities",
                "detail": f"All assessed subjects meet your baseline targets ({best_career['suitability_pct']}% readiness). Use Jobs & Internships to target openings in India.",
            }
        )

    return steps


SKILL_ROADMAP_DETAILS: dict[str, dict[str, Any]] = {
    "SQL": {
        "roadmap": {
            "Beginner": ["Basic SELECT & WHERE queries", "Filtering, sorting (ORDER BY) & DISTINCT"],
            "Intermediate": ["INNER, LEFT & RIGHT JOINs", "GROUP BY, HAVING & aggregations"],
            "Advanced": ["Subqueries & CTEs", "Window functions (ROW_NUMBER, RANK, OVER)"],
        },
        "resources": [
            ("SQLBolt Interactive Lessons", "https://sqlbolt.com/"),
            ("HackerRank SQL Practice", "https://www.hackerrank.com/domains/sql"),
            ("Mode SQL Tutorial", "https://mode.com/sql-tutorial/"),
        ],
    },
    "DBMS & SQL": {
        "roadmap": {
            "Beginner": ["Relational schema, keys & ER diagrams", "Basic SELECT, INSERT, UPDATE & WHERE"],
            "Intermediate": ["Normalization (1NF–3NF) & multi-table JOINs", "GROUP BY, HAVING & aggregate queries"],
            "Advanced": ["Subqueries, CTEs & indexing", "Window functions & query optimization"],
        },
        "resources": [
            ("SQLBolt Interactive Lessons", "https://sqlbolt.com/"),
            ("W3Schools SQL Reference", "https://www.w3schools.com/sql/"),
            ("NPTEL DBMS Course", "https://nptel.ac.in/"),
        ],
    },
    "Python": {
        "roadmap": {
            "Beginner": ["Variables, loops, functions & lists/dicts", "File I/O & exception handling"],
            "Intermediate": ["Object-oriented programming & modules", "Data manipulation with pandas & NumPy"],
            "Advanced": ["APIs, automation scripts & testing", "End-to-end data/backend project packaging"],
        },
        "resources": [
            ("Official Python Tutorial", "https://docs.python.org/3/tutorial/"),
            ("Kaggle Python & Pandas", "https://www.kaggle.com/learn/python"),
            ("HackerRank Python", "https://www.hackerrank.com/domains/python"),
        ],
    },
    "Programming": {
        "roadmap": {
            "Beginner": ["Control flow, functions & arrays/lists", "Debugging & clean code naming"],
            "Intermediate": ["Dictionaries/maps, recursion & OOP", "File handling & unit tests"],
            "Advanced": ["Modular architecture & complexity analysis", "Building real CLI or API applications"],
        },
        "resources": [
            ("Official Python Docs", "https://docs.python.org/3/tutorial/"),
            ("HackerRank Problem Solving", "https://www.hackerrank.com/domains/algorithms"),
        ],
    },
    "Excel": {
        "roadmap": {
            "Beginner": ["Sorting, filtering & conditional formatting", "SUMIFS, COUNTIFS & text/date formulas"],
            "Intermediate": ["XLOOKUP / VLOOKUP & INDEX-MATCH", "PivotTables & slicers"],
            "Advanced": ["Power Query data cleaning", "Dynamic KPI business dashboards"],
        },
        "resources": [
            ("Microsoft Excel Training", "https://support.microsoft.com/en-us/excel"),
            ("Microsoft Learn Data Analysis", "https://learn.microsoft.com/en-us/training/"),
        ],
    },
    "Power BI": {
        "roadmap": {
            "Beginner": ["Connecting CSV/SQL sources & Power Query", "Basic bar, line & KPI visuals"],
            "Intermediate": ["Star schema data modeling & relationships", "Core DAX measures (CALCULATE, SUMX)"],
            "Advanced": ["Time-intelligence DAX & drill-through", "Interactive executive dashboards"],
        },
        "resources": [
            ("Microsoft Learn Power BI Path", "https://learn.microsoft.com/en-us/training/powerplatform/power-bi"),
            ("Power BI Documentation", "https://learn.microsoft.com/en-us/power-bi/"),
        ],
    },
    "Statistics": {
        "roadmap": {
            "Beginner": ["Mean, median, variance & standard deviation", "Probability basics & distributions"],
            "Intermediate": ["Sampling, confidence intervals & correlation", "Normal & binomial distributions"],
            "Advanced": ["Hypothesis testing (t-test, chi-square, p-values)", "Linear & logistic regression interpretation"],
        },
        "resources": [
            ("Khan Academy Statistics", "https://www.khanacademy.org/math/statistics-probability"),
            ("StatQuest Conceptual Guides", "https://statquest.org/"),
        ],
    },
    "Data Structures": {
        "roadmap": {
            "Beginner": ["Arrays, strings & complexity (Big-O)", "Stacks & queues"],
            "Intermediate": ["Linked lists, hash maps & recursion", "Trees & binary search trees"],
            "Advanced": ["Graphs (BFS/DFS), heaps & dynamic programming", "Timed coding interview problems"],
        },
        "resources": [
            ("HackerRank Data Structures", "https://www.hackerrank.com/domains/data-structures"),
            ("NPTEL Programming & DSA", "https://nptel.ac.in/"),
        ],
    },
    "Machine Design": {
        "roadmap": {
            "Beginner": ["Stress, strain & Factor of Safety", "Material selection & engineering fits"],
            "Intermediate": ["Shafts, keys, couplings & bolted joints", "Failure theories & fatigue loading"],
            "Advanced": ["Gear & bearing selection under dynamic loads", "Complete CAD + calculation assembly report"],
        },
        "resources": [
            ("NPTEL Design of Machine Elements", "https://nptel.ac.in/"),
        ],
    },
    "CAD/CAM": {
        "roadmap": {
            "Beginner": ["2D orthographic sketching & dimensions", "3D parametric part extrusion & fillets"],
            "Intermediate": ["Multi-part assemblies & constraints", "GD&T tolerances & engineering drawings"],
            "Advanced": ["CNC toolpath simulation & G-code/M-code", "DFM optimization for manufacturing"],
        },
        "resources": [
            ("Autodesk Student Learning", "https://www.autodesk.com/education/edu-software/overview"),
            ("NPTEL CAD/CAM", "https://nptel.ac.in/"),
        ],
    },
    "Circuit Theory": {
        "roadmap": {
            "Beginner": ["Ohm's law, KVL, KCL & resistive networks", "Series-parallel simplification"],
            "Intermediate": ["Nodal/mesh analysis & Thevenin/Norton", "AC phasors & impedance"],
            "Advanced": ["Resonance, transient RLC & 3-phase power", "LTspice / Simulink circuit verification"],
        },
        "resources": [
            ("NPTEL Basic Electrical Circuits", "https://nptel.ac.in/"),
        ],
    },
    "Power Systems": {
        "roadmap": {
            "Beginner": ["Generation, transmission & distribution layout", "Single-line diagrams & per-unit basics"],
            "Intermediate": ["Transmission line losses & voltage regulation", "Symmetrical & unsymmetrical faults"],
            "Advanced": ["Switchgear, relays & substation protection", "Load flow & grid stability concepts"],
        },
        "resources": [
            ("NPTEL Power System Analysis", "https://nptel.ac.in/"),
        ],
    },
    "Structural Engineering": {
        "roadmap": {
            "Beginner": ["Support reactions, SFD & BMD for beams", "Dead, live & wind load combinations"],
            "Intermediate": ["Singly & doubly reinforced concrete beams (IS 456)", "Slab & column design basics"],
            "Advanced": ["Frame analysis & ductile detailing", "STAAD.Pro / ETABS modeling checks"],
        },
        "resources": [
            ("NPTEL Reinforced Concrete Design", "https://nptel.ac.in/"),
        ],
    },
    "Concrete Technology": {
        "roadmap": {
            "Beginner": ["Cement grades, aggregates & water-cement ratio", "Workability & slump cone test"],
            "Intermediate": ["IS 10262 concrete mix design", "Cube casting, curing & compressive strength"],
            "Advanced": ["Admixtures, durability & non-destructive testing", "Site QA/QC checklist documentation"],
        },
        "resources": [
            ("NPTEL Concrete Technology", "https://nptel.ac.in/"),
        ],
    },
    "Accounting": {
        "roadmap": {
            "Beginner": ["Golden rules, journal entries & ledgers", "Trial balance & bank reconciliation"],
            "Intermediate": ["P&L, Balance Sheet & Cash Flow statements", "GST & TDS compliance basics"],
            "Advanced": ["Financial statement audit & variance checks", "Tally / Excel automated monthly close"],
        },
        "resources": [
            ("ICAI Digital Learning Hub", "https://www.icai.org/"),
            ("Coursera Financial Accounting", "https://www.coursera.org/"),
        ],
    },
    "Finance": {
        "roadmap": {
            "Beginner": ["Time Value of Money & financial ratios", "Liquidity, solvency & profitability metrics"],
            "Intermediate": ["Working capital & cash flow forecasting", "Capital budgeting (NPV, IRR, Payback)"],
            "Advanced": ["3-statement Excel modeling & valuation", "Risk-return & portfolio analysis"],
        },
        "resources": [
            ("NPTEL Financial Management", "https://nptel.ac.in/"),
            ("Coursera Corporate Finance", "https://www.coursera.org/"),
        ],
    },
}


def build_structured_skill_roadmap(
    target_role: str,
    *,
    student: dict[str, Any] | None,
    assessment: dict[str, Any] | None,
    manual_skills: list[dict[str, Any]],
    projects: list[dict[str, Any]],
    certificates: list[dict[str, Any]],
    saved_progress: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Build prioritized, role-specific skill classifications and Beginner->Intermediate->Advanced roadmaps."""
    spec = MULTI_DEPT_CAREERS.get(target_role, MULTI_DEPT_CAREERS["Data Analyst"])
    progress_map = saved_progress or {}
    skill_ctx = _get_student_skill_lookup(student, assessment, manual_skills, projects, certificates)
    s_map = skill_ctx["map"]
    proj_blob = skill_ctx["proj_blob"]
    cert_blob = skill_ctx["cert_blob"]
    weights: dict[str, int] = dict(spec.get("subject_weights") or {})

    # Build deduplicated list of relevant skills for the target role only
    ordered_skills: list[str] = list(spec.get("required_skills") or [])
    seen_low = {s.lower() for s in ordered_skills}
    for subj in weights:
        if subj.lower() not in seen_low:
            ordered_skills.append(subj)
            seen_low.add(subj.lower())

    items: list[dict[str, Any]] = []
    for sk in ordered_skills:
        low = sk.lower()
        ev = _find_skill_evidence(sk, s_map, proj_blob, cert_blob)

        # Resolve target proficiency for this skill
        req_pct = weights.get(sk)
        if req_pct is None:
            for wk, wv in weights.items():
                if low in wk.lower() or wk.lower() in low:
                    req_pct = wv
                    break
        if req_pct is None:
            req_pct = 70
        is_core = any(low == wk.lower() or low in wk.lower() or wk.lower() in low for wk in weights)

        item_key = f"skill_{sk}"
        raw_prog = progress_map.get(item_key, "Not Started")
        prog_status = "In Progress" if raw_prog == "Learning" else raw_prog

        if ev and ev.get("source") == "Assessed" and ev.get("percentage") is not None:
            curr_pct: float | None = float(ev["percentage"])
            source_txt = "Assessed"
            gap_pct = round(max(float(req_pct) - curr_pct, 0.0), 1)
            level_txt = f"{curr_pct:.0f}%"
            is_strong = curr_pct >= float(req_pct) or curr_pct >= 70.0
        elif ev and ev.get("source") == "Manually Added":
            curr_pct = None
            source_txt = "Added in Profile (Not Assessed)"
            gap_pct = None
            level_txt = "Not Assessed (Added)"
            is_strong = False
        elif ev and ev.get("source") in ("Project", "Certificate"):
            curr_pct = None
            source_txt = f"Evidenced in {ev['source']}"
            gap_pct = None
            level_txt = f"Evidenced ({ev['source']})"
            is_strong = True
        else:
            curr_pct = None
            source_txt = "Not Assessed"
            gap_pct = None
            level_txt = "Not Assessed"
            is_strong = False

        # Skill classification (never classify Not Assessed as Weak!)
        if prog_status == "Completed":
            classification = "Completed Learning"
        elif is_strong:
            classification = "Strong Skills"
        elif curr_pct is not None:
            classification = "Skills Needing Improvement"
        else:
            classification = "Not Assessed"

        # Priority calculation
        if curr_pct is not None and gap_pct is not None and gap_pct > 0:
            if (is_core and curr_pct < 50.0) or gap_pct >= 30.0:
                priority = "High Priority"
                prio_reason = f"Core skill for {target_role} with a {gap_pct:.0f}% gap ({curr_pct:.0f}% vs {req_pct}% target)."
            elif gap_pct >= 15.0 or is_core:
                priority = "Medium Priority"
                prio_reason = f"Below {target_role} target ({curr_pct:.0f}% vs {req_pct}% target) — close this {gap_pct:.0f}% gap."
            else:
                priority = "Low Priority"
                prio_reason = f"Small {gap_pct:.0f}% gap to reach {req_pct}% target."
        elif classification == "Not Assessed":
            if is_core:
                priority = "Medium Priority"
                prio_reason = f"Not yet assessed — core skill required for {target_role} ({req_pct}% target)."
            else:
                priority = "Low Priority"
                prio_reason = f"Not yet assessed — helpful supporting skill for {target_role}."
        else:
            priority = "Completed" if prog_status == "Completed" else "On Track"
            prio_reason = f"Meets {target_role} requirements ({level_txt})."

        guide = SKILL_IMPROVEMENT_GUIDE.get(
            sk,
            {
                "meaning": f"Core competency in {sk} applied in {target_role} workflows.",
                "why": f"Employers hiring for {target_role} expect practical fluency in {sk}.",
                "topics": f"Core fundamentals, applied workflows, and real-world use cases in {sk}.",
                "practice": f"Complete 8–10 structured hands-on exercises in {sk}.",
                "project": f"Build a practical mini-project demonstrating {sk} for {target_role}.",
                "resource": "NPTEL / Coursera / Official Documentation",
            },
        )
        rm_detail = SKILL_ROADMAP_DETAILS.get(
            sk,
            {
                "roadmap": {
                    "Beginner": [f"Core terminology & fundamentals of {sk}", f"Basic guided exercises in {sk}"],
                    "Intermediate": [guide["topics"], guide["practice"]],
                    "Advanced": [f"Applied {target_role} case studies", guide["project"]],
                },
                "resources": [
                    ("NPTEL Courses", "https://nptel.ac.in/"),
                    ("Coursera Skill Courses", "https://www.coursera.org/"),
                ],
            },
        )

        items.append(
            {
                "skill": sk,
                "item_key": item_key,
                "classification": classification,
                "priority": priority,
                "priority_reason": prio_reason,
                "current_pct": curr_pct,
                "required_pct": req_pct,
                "gap_pct": gap_pct,
                "level_display": level_txt,
                "source": source_txt,
                "progress_status": prog_status,
                "meaning": guide["meaning"],
                "why": guide["why"],
                "topics": guide["topics"],
                "practice": guide["practice"],
                "mini_project": guide["project"],
                "roadmap": rm_detail["roadmap"],
                "resources": rm_detail["resources"],
            }
        )

    prio_order = {"High Priority": 0, "Medium Priority": 1, "Low Priority": 2, "On Track": 3, "Completed": 4}
    items.sort(key=lambda x: (prio_order.get(x["priority"], 5), -(x["gap_pct"] or 0), x["skill"]))

    counts = {
        "total": len(items),
        "strong": sum(1 for i in items if i["classification"] == "Strong Skills"),
        "need_improvement": sum(1 for i in items if i["classification"] == "Skills Needing Improvement"),
        "not_assessed": sum(1 for i in items if i["classification"] == "Not Assessed"),
        "completed": sum(1 for i in items if i["classification"] == "Completed Learning"),
        "in_progress": sum(1 for i in items if i["progress_status"] == "In Progress"),
    }
    return {
        "role": target_role,
        "spec": spec,
        "items": items,
        "counts": counts,
    }


