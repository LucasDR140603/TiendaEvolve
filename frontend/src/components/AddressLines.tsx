import type { Address } from "../api"
export default function AddressLines({ address }:{ address: Address }){
    return (
    <address className="address-lines">
        <strong>{address.recipient_name}</strong>
        {address.street}
        <span>
            {address.postal_code} {address.city} ({address.country})
        </span>
    </address>
    );
}