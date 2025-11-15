# **DAILY DELIVERYWORKFLOW** 

## **1\. Purpose**

We deliver fresh meals **from our main kitchen** to client drop-off locations (home, work, gym, etc.).  
 We always:

1. **Use in-house drivers first** (limited capacity).

2. When we’re full, **automatically offload extra orders** to trusted 3rd-party couriers (DoorDash / Uber Direct / Roadie).

Goal: every meal delivered on time, with the lowest total cost and zero chaos in the kitchen.

---

## **2\. Daily Flow (Step-by-Step)**

### **A. Before Service (Night Before / Early Morning)**

1. **Orders Lock In**

   * System generates a **Delivery Batch** for each service window (e.g. “Tuesday Lunch”).

   * For each order we know:

     * Client name

     * Exact drop-off address

     * Preferred delivery window (e.g. 11:30–1:00)

     * Any special notes (gate codes, drop instructions, allergies)

2. **Staffing & Capacity Confirmed**

   * Operations confirms:

     * How many drivers are available today

     * Max **stops per driver** (e.g. 18 stops/driver for lunch)

   * System calculates **max in-house capacity**:

      **of drivers × stops per driver \= total in-house deliveries we can handle**

3. **Address Check**

   * System verifies all addresses and maps them.

   * Any “bad” or missing addresses appear in an **Exceptions List** for a staff member to fix before routing.

---

### **B. Routing & Overflow Decisions**

4. **Count Today’s Orders**

   * Example:

      Today’s lunch batch \= 72 orders

5. **Capacity Check**

   * Example capacity:

      3 drivers × 18 stops each \= 54 in-house stops  
      → 54 can go with our drivers, **18 must be offloaded** to 3rd party.

6. **Select In-House vs 3rd Party**

   * System ranks orders based on rules we define (examples):

     * Keep VIPs or close-by locations in-house

     * Offload far or awkward locations to 3rd party

   * Result:

     * **In-house list** (goes to our drivers)

     * **Overflow list** (goes to DoorDash/Uber/Roadie)

7. **Build Routes for In-House Drivers**

   * System automatically creates **optimized routes**:

     * Route 1: Driver A – ordered list of stops, ETAs

     * Route 2: Driver B

     * Route 3: Driver C

   * Each route shows:

     * Stop sequence

     * Client info

     * Estimated arrival window

---

### **C. 3rd-Party Deliveries (Overflow)**

8. **Get Quotes**

   * For each overflow order, system asks one or more providers:

     * **DoorDash Drive**

     * **Uber Direct**

     * **Roadie** (for larger or longer-distance trips)

   * Each provider returns:

     * Can they deliver? (yes/no)

     * Price

     * ETA

9. **Choose Provider & Create Job**

   * System applies rules, e.g.:

     * Use preferred provider (say Uber Direct) if price \< $$ limit

     * If not available or too expensive, try next provider

   * Once chosen, system:

     * Confirms the job via their API

     * Stores the **job ID** and **tracking link**

     * Marks the order as “3rd-party delivery”

---

### **D. Kitchen, Handoff & Tracking**

10. **Production Timing**

* System calculates when each meal should be fired:

  * In-house routes: ready by driver departure time

  * 3rd-party: ready by courier pickup window

* Meals are labeled clearly with:

  * Client name

  * Address

  * Route/Provider (Driver, DoorDash, Uber, Roadie)

  * Any special instructions

11. **Handoff**

* **In-house drivers**:

  * Check their route list (tablet/printed).

  * Load meals in stop order (rack or bags labeled by route).

* **3rd-party couriers**:

  * Pick up from a clearly marked **3rd-Party Pickup Rack**.

  * Staff verify job ID and name before releasing the bag.

12. **Live Tracking & Issues**

* Dispatcher screen shows:

  * In-house routes: planned vs actual progress.

  * 3rd-party: statuses from provider (picked up, on the way, delivered).

* If a delivery fails (can’t find address, customer not home, etc.):

  * System flags it.

  * Ops decides: reattempt, call client, or reassign.

13. **End of Day**

* Review:

  * **of in-house stops per driver**

  * **and cost of 3rd-party jobs (by provider)**

* Adjust:

  * Future driver schedules

  * Rules for when to offload to 3rd party

  * Pricing or surcharges to clients if needed

---

## **3\. 3rd-Party Provider Cheat Sheet (Ops View)**

* **DoorDash Drive**

  * Good for: standard meal deliveries within \~5–15 miles.

  * Pricing: typically per-order fee based on distance; example structure around **$7–$10+** with per-mile add-ons.

  * You get: on-demand Dashers, status updates, and tracking links.

* **Uber Direct**

  * Good for: fast on-demand delivery with strong tracking; many regions.

  * Pricing: per-delivery fee, often **$7+** depending on distance, speed, region.

  * You get: strong real-time courier tracking, frequent status pings.

* **Roadie**

  * Good for: bigger loads, longer hauls, and coverage into suburbs/rural.

  * Pricing: distance \+ size/weight; usually negotiated for volume.

  * You get: larger vehicle options and UPS-backed network.

