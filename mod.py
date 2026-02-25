def calculate_derivative(poly):
    derivate_computed = {
        "computed": [], 
        "pretty": [],
        "poly": []     
    }
    for i in range(len(poly)):
        constant = int(poly[i][0][0])
        power = int(poly[i][1])
        derivate_computed["poly"].append([constant, power])
        dev_power = 1
        derivative = constant * power
        new_power = power - dev_power
        derivate_computed["computed"].append([derivative, new_power])
        if new_power == 0:
            pretty_term = f"{derivative}"
        elif new_power == 1:
            pretty_term = f"{derivative}x"
        else:
            pretty_term = f"{derivative}x^{new_power}"
        derivate_computed["pretty"].append(pretty_term)
    return derivate_computed


def pretty_print_derivate(poly):
    result = calculate_derivative(poly)
    pretty_terms = result["pretty"]
    expression = " + ".join(pretty_terms)
    expression = expression.replace("+ -", "- ")
    return expression

def calculate_integral(poly):
    integral_computed = {
        "computed": [],    
        "pretty": []         
    }
    for i in range(len(poly)):
        constant = int(poly[i][0][0])
        power = int(poly[i][1])
        new_power = power + 1
        integral_coeff = constant / new_power
        integral_computed["computed"].append([integral_coeff, new_power])
        if integral_coeff == int(integral_coeff):
            coeff_str = str(int(integral_coeff))
        else:
            coeff_str = f"{constant}/{new_power}"
        if new_power == 0:
            pretty_term = f"{coeff_str}"
        elif new_power == 1:
            pretty_term = f"{coeff_str}x"
        else:
            pretty_term = f"{coeff_str}x^{new_power}"
        integral_computed["pretty"].append(pretty_term)
    if integral_computed["pretty"]:
        integral_computed["pretty"][-1] += " + C"
    else:
        integral_computed["pretty"].append("C")
    return integral_computed


def pretty_print_integral(poly):
    result = calculate_integral(poly)
    pretty_terms = result["pretty"]
    expression = " + ".join(pretty_terms)
    expression = expression.replace("+ -", "- ")
    expression = expression.replace("+ C", " + C").replace("- C", " - C")
    return expression


def compute_poly_modulo(value=None, poly=None,type=None):
    total = 0
    
    computed_terms = poly.get("computed", [])
    if type == "poly":
        computed_terms = poly.get("poly", [])
    
    print(computed_terms)
    sum_of_power = 0
    for term in computed_terms:
        if isinstance(term, dict):
            coefficient = term.get("coefficient", 0)
            power = term.get("power", 0)
        else:
            coefficient = term[0]
            power = term[1]
            sum_of_power+=power
        total += coefficient * (value ** power)
    remainder = total%sum_of_power
    return {"equation_result":total, "sum_of_power":sum_of_power, "remainder": remainder}



def find_modulo_polynomial(value, polynomial):
    result 




poly = [["4x", 4], ["3x", 5], ["2x", 3]]
result = calculate_derivative(poly)
print(result)
value = 353425
poly_comp = compute_poly_modulo(value=value, poly=result, type="poly")
print(poly_comp)

