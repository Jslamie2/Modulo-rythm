from graph import graph_modulo_results


def calculate_derivative(poly):
    derivate_computed = {"computed": [], "pretty": [], "poly": []}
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
    integral_computed = {"computed": [], "pretty": []}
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


def compute_poly_modulo(value=None, poly=None, type_of_compute=None):
    computed_terms = []
    if type_of_compute == "derivative":
        computed_terms = calculate_derivative(poly).get("computed", [])
    elif type_of_compute == "integral":  # Fixed: removed leading space
        computed_terms = calculate_integral(poly).get("computed", [])
        print(computed_terms)
    elif type_of_compute == "poly":
        computed_terms = poly
    sum_of_power = 0
    total = 0
    
    for i in range(len(computed_terms)):
        if type_of_compute == "poly":
            coefficient = int(computed_terms[i][0][0])
            power = int(computed_terms[i][1])
        else:
            coefficient = computed_terms[i][0]
            power = computed_terms[i][1]
        
        sum_of_power += power
        total += coefficient * (value ** power)
    
    remainder = total % sum_of_power if sum_of_power != 0 else 0
    return {
        "equation_result": total,
        "sum_of_power": sum_of_power,
        "remainder": remainder,
    }


def find_modulo_polynomial(total_iteration, poly, type_of_compute):
    results = []
    for value in range(1, total_iteration + 1):
        result = compute_poly_modulo(value=value, poly=poly, type_of_compute=type_of_compute)
        results.append({
            "value": value,
            "equation_result": result["equation_result"],
            "sum_of_power": result["sum_of_power"],
            "remainder": result["remainder"]
        })
    
    return results



poly = [["2x", 2], ["4x", 3], ["2x", 3]]

# value = 20
# poly_comp = find_modulo_polynomial(total_iteration=value, poly=poly, type_of_compute="derivative")
# for i in poly_comp:
#     print(i["remainder"])

# Generate more points to see the pattern clearly
print("Generating 100 iterations...")
# results = find_modulo_polynomial(100, poly, "poly")

# Graph it
# graph_modulo_results(results, title="Integral Modulo Polynomial (n=100)")

# Compare with derivative
results_deriv = find_modulo_polynomial(100, poly, "derivative")
graph_modulo_results(results_deriv, title="Derivative Modulo Polynomial (n=100)")