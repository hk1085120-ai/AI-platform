from django.shortcuts import render, redirect
from .forms import ProductForm
from .models import Product
import ollama

def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST)

        if form.is_valid():
            product = form.save(commit=False)

            # If user clicked "Generate AI Details"
            if 'generate' in request.POST:
                if not product.description.strip():
                    try:
                        response = ollama.chat(
                            model="llama3.2",   # ✅ use a model you have installed
                            messages=[{"role": "user", "content": f"Write a professional product description for {product.name} in category {product.category}"}]
                        )
                        product.description = response.get("message", {}).get("content", "No description generated")
                    except Exception:
                        product.description = "AI description unavailable"

                if not product.price or product.price == 0:
                    try:
                        price_response = ollama.chat(
                            model="llama3.2",
                            messages=[{"role": "user", "content": f"Suggest a reasonable price for {product.name} in category {product.category}"}]
                        )
                        product.price = float(price_response.get("message", {}).get("content", "100.00"))
                    except Exception:
                        product.price = 100.00

                # Re‑render form with AI suggestions (not saved yet)
                form = ProductForm(instance=product)
                return render(request, 'add_product.html', {'form': form, 'ai_preview': True})

            # If user clicked "Confirm & Save"
            else:
                product.save()
                return redirect('product_list')

    else:
        form = ProductForm()

    return render(request, 'add_product.html', {'form': form})


def product_list(request):
    products = Product.objects.all()
    return render(request, 'product_list.html', {'products': products})
