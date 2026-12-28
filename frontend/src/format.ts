const euros = new Intl.NumberFormat("en-IE", { style: "currency", currency: "EUR" });
const dates = new Intl.DateTimeFormat("en-IE", { dateStyle: "medium", timeStyle: "short" });

export const formatPrice = (cents: number) => euros.format(cents / 100);

export const formatDate = (iso: string) => dates.format(new Date(iso));

const days = new Intl.DateTimeFormat("en-IE", { dateStyle: "medium" });

export const formatDay = (iso: string) => days.format(new Date(iso));

const clock = new Intl.DateTimeFormat("en-IE", { timeStyle: "short" });

export const formatTime = (iso: string) => clock.format(new Date(iso));