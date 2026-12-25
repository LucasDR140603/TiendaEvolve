import { useState } from "react";
import { Link } from "react-router-dom";
import { useCart } from "../cart";
import { formatPrice } from "../format";
import { useSession } from "../session"
import AddressLines from "../components/AddressLines";
export default function Cart(){
    const { cart, setQuantity, removeItem, placeOrder } = useCart()
    const { user, shippingAddress } = useSession()
    const [placing, setPlacing] = useState(false)
    if (!cart || cart.items.length === 0) {
        return (
        <p className="status">
            Your cart is empty. <Link to="/">Back to the shop</Link>
        </p>
        );
    }
    async function submit() {
        setPlacing(true);
        const order = await placeOrder();
        setPlacing(false);
        if (order) window.location.href = order.checkout_url;
    }
    return (
        <>
        <table>
            <thead>
                <tr>
                    <th>Product</th>
                    <th>Price</th>
                    <th>Quantity</th>
                    <th>Subtotal</th>
                </tr>
            </thead>
            <tbody>
                {cart.items.map((item)=>(
                    <tr key={item.product_id}>
                        <td>
                            <img src={item.image_url} alt="" width="56" height="42" />
                            {item.name}
                        </td>
                        <td>{formatPrice(item.price_cents)}</td>
                        <td>
                            <button
                                type="button"
                                aria-label={`One fewer ${item.name}`}
                                disabled={item.quantity === 1}
                                onClick={() => setQuantity(item.product_id, item.quantity - 1)}
                            >
                                −
                            </button>
                            <span>{item.quantity}</span>
                            <button
                                type="button"
                                aria-label={`One more ${item.name}`}
                                onClick={() => setQuantity(item.product_id, item.quantity + 1)}
                            >
                                +
                            </button>
                        </td>
                        <td>{formatPrice(item.subtotal_cents)}</td>
                        <td>
                            <button
                            onClick={() => removeItem(item.product_id)}
                            >
                            Remove
                            </button>
                        </td>
                    </tr>
                ))}
            </tbody>
            <tfoot>
                <tr>
                    <th colSpan={3}>Total</th>
                    <td className="price">{formatPrice(cart.total_cents)}</td>
                    <td />
                </tr>
            </tfoot>
        </table>
        {user ? (
        <section className="shipping-to">
            <h3>Shipping to</h3>
            {shippingAddress ? (
            <>
                <AddressLines address={shippingAddress} />
                <p className="field-hint">
                    <Link to="/account">Change it in your account</Link>. The order keeps the
                    address it was sent to, even if you move later.
                </p>
            </>
            ) : (
            <p className="status">
                No shipping address yet. <Link to="/account">Add one in your account</Link>{" "}
                so this order knows where to go.
            </p>
            )}
        </section>
        ) : (
        <p className="status shipping-to">
            <Link to="/auth">Sign in</Link> to send this order to your address.
        </p>
        )}
        </>
    )
}