"""
Chart Comparison Tool - Create side-by-side comparison
"""

import sys
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.image as mpimg

sys.path.insert(0, str(Path(__file__).parent.parent))


def create_comparison(v1_path, v2_path, output_path):
    """Create side-by-side comparison of V1 and V2 charts"""
    
    print("\n[COMPARISON] Creating side-by-side comparison...")
    
    # Read images
    try:
        img_v1 = mpimg.imread(v1_path)
        img_v2 = mpimg.imread(v2_path)
    except Exception as e:
        print(f"[ERROR] Could not read images: {e}")
        return
    
    # Create figure with two subplots
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(20, 8))
    
    # Display V1
    ax1.imshow(img_v1)
    ax1.set_title('V1 - Initial Chart', fontsize=16, fontweight='bold', color='blue')
    ax1.axis('off')
    
    # Display V2
    ax2.imshow(img_v2)
    ax2.set_title('V2 - Improved Chart', fontsize=16, fontweight='bold', color='green')
    ax2.axis('off')
    
    # Add overall title
    fig.suptitle('Chart Comparison: Before vs After AI Reflection', 
                 fontsize=18, fontweight='bold', y=0.98)
    
    # Save comparison
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    
    print(f"  [OK] Comparison saved to: {output_path}")


def main():
    print("\n" + "="*70)
    print("  Chart Comparison Tool")
    print("="*70)
    
    # Define paths
    base_dir = Path(__file__).parent.parent
    
    # Stock charts
    stock_v1 = base_dir / "outputs/charts/stock_detailed_v1.png"
    stock_v2 = base_dir / "outputs/charts/stock_detailed_v2.png"
    stock_comparison = base_dir / "outputs/charts/COMPARISON_stock.png"
    
    # Sales charts  
    sales_v1 = base_dir / "outputs/charts/demo_sales_comparison_v1.png"
    sales_v2 = base_dir / "outputs/charts/demo_sales_comparison_v2.png"
    sales_comparison = base_dir / "outputs/charts/COMPARISON_sales.png"
    
    # Create comparisons
    if stock_v1.exists() and stock_v2.exists():
        print("\n[STOCK] Creating stock chart comparison...")
        create_comparison(str(stock_v1), str(stock_v2), str(stock_comparison))
    else:
        print("\n[SKIP] Stock charts not found")
    
    if sales_v1.exists() and sales_v2.exists():
        print("\n[SALES] Creating sales chart comparison...")
        create_comparison(str(sales_v1), str(sales_v2), str(sales_comparison))
    else:
        print("\n[SKIP] Sales charts not found")
    
    print("\n" + "="*70)
    print("Comparison complete! Open the COMPARISON_*.png files")
    print("="*70)
    
    print("\n[KEY DIFFERENCES TO LOOK FOR]")
    print("  1. Figure size (V2 should be wider)")
    print("  2. X-axis label rotation (V2 labels should be at 45 degrees)")
    print("  3. Overall layout spacing (V2 should be less crowded)")
    print("  4. Font sizes (V2 may have adjusted sizes)")
    
    print("\n[TIP] Zoom in on the x-axis area to see the rotation difference!")


if __name__ == "__main__":
    main()

