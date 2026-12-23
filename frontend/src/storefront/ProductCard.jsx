import { Link } from "react-router-dom";
import { useCart } from "../context/cartContextObject";
import { useToast } from "../context/toastContextObject";
import {
  formatINR,
  handleProductImageError,
} from "../utils/formatters";

function ProductCard({ product }) {
  const { addItem } = useCart();
  const { showToast } = useToast();

  const handleQuickAdd = () => {
    const result = addItem(product, 1, true);
    if (!result.added) {
      showToast(`'${product.name}' is out of stock.`, "warning");
    } else if (result.capped) {
      showToast(
        `Maximum available stock (${product.stock}) reached for '${product.name}'.`,
        "warning",
      );
    } else {
      showToast(`Added '${product.name}' to your cart.`, "success");
    }
  };

  return (
    <article className="og-product-card">
      <Link to={`/product/${product.id}`} className="og-product-media">
        <img
          src={product.image_url}
          alt={product.name}
          loading="lazy"
          onError={handleProductImageError}
        />
        {product.is_out_of_stock ? (
          <span className="og-stock-pill og-stock-out">Out of Stock</span>
        ) : product.is_low_stock ? (
          <span className="og-stock-pill og-stock-low">
            Only {product.stock} left
          </span>
        ) : (
          <span className="og-stock-pill og-stock-in">In Stock</span>
        )}
      </Link>

      <div className="og-product-body">
        <div className="og-product-meta">
          <span>{product.category}</span>
          <span className="og-product-brand">{product.brand}</span>
        </div>

        <Link to={`/product/${product.id}`} className="og-product-title">
          {product.name}
        </Link>

        <p className="og-product-desc">
          {product.description || "Engineered for dependable everyday performance."}
        </p>

        <div className="og-product-footer">
          <div className="og-product-price">
            {formatINR(product.price)}
            <small>Incl. all taxes</small>
          </div>

          <button
            type="button"
            className="og-add-btn"
            disabled={product.is_out_of_stock}
            onClick={handleQuickAdd}
          >
            <i
              className={`bi ${
                product.is_out_of_stock ? "bi-slash-circle" : "bi-bag-plus"
              }`}
              aria-hidden="true"
            ></i>
            {product.is_out_of_stock ? "Sold Out" : "Add"}
          </button>
        </div>
      </div>
    </article>
  );
}

export default ProductCard;
