# JACON meeting notes, 2 Sep to 30 Nov 2026

Team notes from meetings with Panthalassa and Prof. Gallicchio, and the team's own log. Notetakers as named in each entry
(Emmy, Sofia, Sorin; the 12 Nov entry is Cody's notes after the meeting). Given by Sorin on 10 Dec 2026 and added here by
Sorin's Claude, word for word and in the order given (first the meeting notes, then the team log). Only change: leading tabs
removed so GitHub does not show those lines as code. Date index, cross-checks and notes: [`README.md`](README.md).

---

11/12/2026
Cody’s notes post-meeting:

* Kris was just as puzzled about the two different durations of "Romeo"
* There are two differences between our test setup and yours. We used a different serial number RACON than what you used. Our Furumo was a different model.
* The RACON that you possess was delivered to you directly from the repair. We did not test it after the repair.
* The expected transmit distance is ideally the horizon in line of sight (see https://navcen.uscg.gov/radar-beacons — 15 nautical miles; there is a bunch of other useful characteristics there too)


11/05/2026

* Updates: ED chain continuing; Sorin plugged in the chain from RX to VCO, figuring out how to calibrate the frequency identification curve the best (get the 1-to-1 well)
   * Adjust the difference between the cable length [the splitter-mixer stage] 
   * Still some time needed to get that part done
* Continuing the work!
* Potentially going into port of LA / Long Beach to record the background there
   * Ideally even get the signal from a real operating RACON to replay later
   * And the signal from multiple ships at the same time - we can play the recording of many ships and see how we perform 
* Midyear report – probably informal, start of the final one
   * Thoughts on the antenna: size is a question, the smaller the better – so that the pressure vessel is smaller
* Antenna stuff [medium priority, but start looking into it for the report!]
   * Shorter but fatter is OK
   * It’s probably higher for directionality; can we waste it – if yes, we can shorten it. Understand the numerical trade-off to understand how much we can “compress” the antenna by
   * For Ocean-4 the antenna might be bigger to have multiple Starlinks etc.; we don’t know the exact height yet, but the smaller the better (less tall)
      * Ocean-3: locked into the pressure vessel for now; there will be 4!
      * Maybe put the HMC prototype into Ocean-3 for tests, later on
   * Must fit within the radom + look up the official maritime specs: Resolution 1601 “best practices,” nothing superseded it yet
   * 4 antennas around the buoy and then combine signals from them?
   * Alternative option: a flexible antenna, harder to design but easier to use later


* Might not need the S-band? Maybe? Since the general requirements are so general and vague, and it’s just that the thing must receive and transmit
   * (?) But we did see the more serious maritime legal specs, maybe there are limitations to consider there?

10/29/2026

* Gave updates so far: antenna receive/transmit, foam around the Furuno; next step
* Still need the signals examples if possible
* Spectrum analyzer: a bit tricky to capture the bandwidth in time, but should be possible to do so (Prof) < potentially special software needed
* We have all the instruments provided!
* Calibration kit: only for transmit, but below 6 GHz it has been fine
* It has gotten much easier to design PCBs with Claude, so we’ll probably go to that stage earlier than expected. So, after we verify that all the modules are doing roughly what we expect them to do, we can order a PCB instead of bothering with modules more (Prof)
   * So, pivot from analog modules to PCB + FPGA setup
   * Shrinking size, more reliable, easier to use
   * Everything that happens below GHz-ish can be designed onto the PCB, design in Nov-Dec, order it over the winter break and then get it for the beginning of the next semester
* 11/6 Launch party in Portland, come if you’re in the area :) 

10/15/2026

* Signal: they will send it to us soon
   * Look up RACON standard for the response too
* Planning to take the Furuno antenna out soon to get the clean signal
* VNA: it is also SDR too, learn to use it properly
   * Get it done before the field takeout
   * Record everything that happens at a trigger
* PCBs are not too hard – easier than the components altogether. Especially easy if we need to change bias levels quickly
   * Stuff around 1ish GHz can be put on the PCB
   * Later on: in parallel play with the 9ish GHz modules and the PCB and the antenna. The Vivaldi antenna is for tests; the horn antennas will still not be sufficient, we’ll have to 
* Be careful with the envelope detectors! Power on with DC supply first, and then put in RF. Relatively easy to burn

9/24/2026

* The debug of the Furuno turning on: did not turn the know from the leftmost position. Will test right after the meeting
* Did not plug in the RACON yet (24 W definitely, about 5-6 A – put the power supply at 8 A)
* Keysight, dual channel – Panthalassa will send?
* For the near future: two parallel tracks, circuitry (the nonlinearity issue; collaborating with Annika on the envelope detection) and making the RACON work
* Frequency of the meetings? → good right now
* Presentation: send a draft over! Google Slides is fine
   * Show the Furuno with the RACON over video
   * Goal: deconstruct, recompose
   * Show the end state that it works
* Prof Jason is getting another power supply for the RACON


9/17/2026
Notetaker: Emmy
2026-09-17 Jacon Convo with Jason

* Cascade mini circuits until any input we care about ends up saturating
* After limiting amp, signal at known amp, unknown freq within the range 1.0-1.2 GHz
* Envelope detector same as Annika’s (also comparator, DAC) (In this area, bottom right we care all about amp. Not freq., opposite for bottom left)
* Apply 24 V to radar and look at screen, minimum 40 feet you have to be (down the hall)


Sorin’s notes:
We need 24 V input to something. We are going to power from a “nice power” voltage / current source.

We will need to find the power cables - we have to strip one end of a wire and connect power properly (don’t reverse it!). 

For safety, stand ~ 20 + feet away. We are using a microwave. It’s probably safe because we don’t have a lot of time for power, and human bodies care about average power.

Company name: Furuno. 

9/10/2026

Notetaker: Emmy

Questions for Liaison:


Physical dimensions?

In general, the same size as theirs or smaller would be ideal… they will work on getting us some more physical dimensions.

Dream plan: get something working with mini modules (that will be large), then make a printed circuit board with teeny tiny versions of those modules. That will be the version we iterate on to decrease size.

Stack of a couple things: FDJ, SMA modules we don't want to deal with ourselves
How narrow you want the beam determines the height of antenna

Circuit cards will take up way less space than the antenna. Antenna is what it is, but we can rearrange things. Planar instead of cylindrical? That'd be better for us too!

Fill the entire 20 ms with the signal? How much is safety factor?

Ask on slack! It would be good to test out Slack messaging. 

Would we ever change from Romeo to another letter?

Nice to have the ability to change, but only R will be required. 

Any expectations for our progression?

A big milestone would be proof of concept, they can come check out our progress. 


Other:

* He will work on getting the racon shipped. Little stuff we can get ourselves. 
* Subgroups work separately, as we are constricted by time.
* We have a free trial on slack that ends in 2 months :(
* Don't forget about the smaller GHz version! We can maybe reuse some things from 9.0, maybe not. We will only see 9.0 GHz if we use our device, e.g. out in Longbeach. So: get working for higher frequency, then just scale for smaller frequency. Antenna design may be different!



From them




From Gallicchio on the Phase detector:


9/3/2026
Notetaker: Sorin

Key takeaways:

They can send us their VNA. DON’T BREAK THIS, IT'S SUPER EXPENSIVE. 

Racon has to respond to both S(2.9 to 3.1 GHz) and X (9.3 to 9.5 GHZ) bands.
Response Rate: 677 nanoseconds
For power saving, we should use interrupts or watchdog timers. Listen for when radar is
 received, then leave the sleep and respond to transmissions for a while, and go back to 
sleep. Limited to solar panels and batteries (maybe? Or we could hook up to the power
that is being produced by the buoy?)

We will receive a frequency that is a few MHz within a GHz range, and respond within a fraction of a percent of the same frequency using 

FLO’s (Frequency Lock Oscillator) (Cody’s idea), or maybe a Delay Line (Gallicchio’s Idea). 

Ringing is bad (rf does has bad feedback that damages circuits in weird ways. Hard to troubleshoot). You can measure 0-90% looks perfectly fine, 10-100% is perfect, but 0-100% sucks. Why? Its hard. 

Be very nice to VNAs. Expensive as shit. Always run through a divider. Basic power supply double check. Normal source voltage is 51 volts, except marine safety which is 24 (or sometimes 12). COTS = commercial off the self, not custom. NOT COTS. 

USE SLACK FOR QUESTIONS IF WE HAVE

TODOS:

* Make a list of items we need. Send them a link to the VNA that we want to buy. 
* Should I reach out to people at SIO for boats or if we can look at / test with their instrumentation / racons? 
* Sofi add us to your slack community



Questions:

What dimensions we are working with: 
PCB packaging needs to fit within their pressure vessel, but that is later phase
(second semester?). Depends on Antenna design, and analog electronics -> 
squished electronics. 

* They will get it to us, but not important for initial design and testing - we will make a pcb later. They need proof of concept (double check this).


Electrical isolation:

* Are we worried about EMI damaging other components? What maximum power do we have? Other technical specs? Should we ask
   * Stay at the same specs as Raycon. We have to be powerful enough to have ranging. 5 watts at the upper end for the transmit pulses. Look at Antenna Specifications on the SeaBeacon 2 spec sheet.
   * Starlink units, x band is the main concern. We don’t have to deal with stuff passing 5.8, so second harmonic is going to be fine. 2.9-3.1 is the main worry. Don’t make a sad amplifier. Class C (what is this?), but hard filtering network - don’t spew all over.  

Codes:
How many symbols do you need per transmission, is it the same of
different for each buoy

* JUST THE LETTER R, ROMEO. 
   * Romeo - napsac 16-01. US coast guard recommendations for unmanned maritime systems (2016) for UAVs on the water. Raycon uses Romeo. .-. DOT DASH DOT. 
   * 700 start, + 25 microseconds after that. 



References:
Seabeacon docs: [link](https://www.tidelandsignal.com/wp-content/uploads/2021/12/seabeacon-2-datasheet-4.pdf)

napsac 16-01. US coast guard recommendations for unmanned maritime
 systems (2016) for UAVs on the water: [Navigation Safety Advisory Council (NAVSAC) Resolution 16-01 (Supersedes Resolution #13-05) Unmanned Maritime Systems Best Prac](https://maritimesafetyinnovationlab.org/wp-content/uploads/2016/06/navsac-resolution-16-01-unmanned-maritime-systems-ums-best-practices-final-05-may-2016.pdf)


Marine radar systems, (S band and X band)
Look at other commercial RACON datasheets (they are similar - look for the vast 
differences vs similarities).



K(kay)ris Amundson (networking and comms on energy buoy, maritime safety equipment)

Chris Halseth (Physics EE. RF background, electronic warfare, radar jamming)

Cody Gabrial (EE, systems, Intel)



Budget: 
$12k (if it's ebay stuff), $20k (more spec'd out), $40k (they give us detailed description, we do it from scratch).
They are buying their test unit. They are not sending us a Racon (they have 3, all mission critical. One in repair from overvoltage). Each is $40k. They might ship us one as space storage, kept at HMC. They would pay for overnight shipping if they need it back. 

Any moderate sized boat going to the ocean should have one.

Simulation software (pause on it for a bit). Probably not happening until we have the PCB and an Antenna. Open-source maybe good, but definitely slow. A lot of documentation.

Antenna portion - quarter wave phase, dipole radiator. They’ll get back to us on antenna configuration. Maybe put it on upper radum, still VHF. 

Focus on 

* transmission line, 
* matching network, 
* response circuitry. 
* Circular polarized, take projection losses.

Line amplifiers isn’t that “heavy of a lift”. Passive splitter and amplifiers. Matching network main issue?

To look up:
Nautical mile zoom level?


TIDELAND SEA BEACON TWO (AIS built in (vhf, how ships communicate in line of sight horizon. Digital protocol - ship name, course, speed, etc. More than radar beacon.) X band vs not X band.

“OPS DOME” - maritime safety pressure vessel. The interior is a clean climate, dust free - no harsh shielding needed for our design. Lightning diversion. 

Pulse Romeo Code DOT DASH DOT

Green vs yellow: Strength? Shadow of previous pulse? 

They currently use a Patch Antenna Phased Array. Extremely High gain antenna. No beamsteering, no retro reflection, 


Racon has its own power saving timer (has solar panels and small battery. Only sends a response every so often. It has a sleep mode. If it hears radar it wakes up and then responds.)

We’ll have to emulate a radio pulse to test it. It would be nice if we can get a source. 

We’ll have to step down frequency to handle it well for our electronics, and then step up. 

Things i oversaw from their photos:

* Furuno radar module
* Max marine electronics





11/24/2026
Emmy and Sofi have tested the comparator for a while individually with 2 CGRs, 1 power supply, and an oscilloscope with 4 probes. There was 1 good data point taken, and the rest just went south. The focus now is to assemble systems

* The probeless test CGR into CGR, no oscope, check resistors and caps
* Final report?
* Careful prompt over Thanksgiving
* Radar pulse from antenna all the way to sending it back-ish / VCO / at least the keying switch

9/17/2025
Notetaker: Sorin

For testing:
We needed to put a 50 ohm termination after the cable on the splitter that was open. We should measure the attenuation from the splitter block, as well as from the cables, etc. We want to test everything to have a solid understanding of exactly what we are looking for. We want to understand the non linearity. 

Jacon Notes:
Low noise amplifier has low thermal noise.

50 ohm splitter on the rx side goes to rf limiting amplifier, which will clip any signals that we care about to the maximum (they would look like square waves). We would then be able to filter / go through the phase detector to get it to work (filtering probably not needed, we don’t have use for a perfect sine wave).

The envelope detector and comparator only cares about amplitude. 





9/15/2026
Notetaker: Sorin

Questions for Gallicchio:


1. We hooked it up, it dun work ( we see the same frequency we put in). 
2. We had ~ 10 dB attenuation from the signal along each wire (3 wires), and through the splitter -> wires -> combiner, we had ~60 db? (TODO: CHECK NUMS, MY MEMORY IS BAD)
   1. -35dbm
   2. -40 for RF input IF output





2026-09-02
Notetaker: Sorin

Next steps:

* Watch Gallicchio videos ( -> resources)  (due next tuesday?)
* Play with SDR and RF simulations to pick up AM/FM (idk which) (try to do by Tuesday?)



Core ideas:

* Goal
   * We need to send out morse code to a radar to physically draw dots and dashes as imaginary radar returns - i.e. look as if there were dot and dash objects behind the buoy 
   * 1ns = 1 foot, absolute max of 700 ns delay (ideal ~ 200-400 ns)
   * As cheap as possible
   * Experiment with low frequency, find similitude, and then scale up. Check simulations


* Technical:
   * Multiplying two (or more) cosines just makes two cosines with the sum of frequency and difference of frequency
   * 
   * Patch / Plate antennas as cheap alternative
      * We need a low form factor, but can start prototyping with a large sheet. (Be wary of large sheet being an unrealistically good ground plane OR a noise source, depending on what the environment is - fluorescent lights and 60 hz noise are very loud and couple strongly to metal)


Resources:

* learnSDR github and youtube (see ~ the first 10, 30 mins each)


Things to look up:

* Phase Lock Loop
* Voltage Controlled Oscillator
* In phase in quadrature mixing (sine and cos waves)

---

2026-11-30
Sofi: the last 2 weeks were debugging the comparator tests, but it doesn’t make that much sense anymore to continue them. Giving it all one final try and then assembling the entire chain from ED to keying switch.

2026-11-16
// We did meet in these two weeks, but I guess we never took the notes — everyone worked on their parts and pushed necessary updates to the Github.

For Sofi to bring up at the meeting: https://navcen.uscg.gov/radar-beacons

* 15 nautical miles


2026-10-28
Sofi to ask Prof Gallicchio:

* The male-to-male BNC connection for better measurement of V_RMS for the ED test sweeps & future calibration like that
* Comparator: 
   * how to hook up the output from it to the computer and other devices?
   * 100 ohm resistor thing??
   * Any precautions?
   * Why not the 600-model one?
   * Use the CGR or the IcePi for the tests from the comparator?
   * FPGA: after we know exactly all values for the calibration or not necessarily? Or start soon, then refine as we get the values?
* For actual setup: do I understand correctly that we will tune the actual full branch there already when we know the rough amplitude from the antenna branch, and for now it’s just the “assemble and see” stage?
   * We still have not fully done the perfect calibration of the frequency identification part: we have assembled it and saw how it looks like, but we still need to identify a proper length of the cables for the proper diff
      * Also: estimate temperature effects in the future and have margin for them? Shouldn’t be too bad, but important to consider later on
   * Still need the signal from Panthalassa, will bump
   * Slack access
* We need to measure a bunch of s-parameters! Like a lot of them


2026-10-26
Sorin: PLL tests
Sofi: envelope detector first tests, starting with the ED component itself, see notes in the “Assembly” doc

// Sorin did a bunch of work with testing antennas in the meantime, 10/25 and 10/26

2026-10-12

* Split across us three which parts are left to test
* Emailed Prof Jason with which components are to be ordered
* Envelope detector: figure out how our signal will look like, probably ask the company
* For Wed, Sofi and Emmy make sure that they ask their questions within the first 20 out of 30 minutes we have with the Prof
* Sorin connected to the new VNA!


Ask Prof:

* Signal profile for the envelope detector / calibration envisioned?
* New parts




2026-10-11
General link: https://claude.ai/artifact/Mhroon11v2Q9DAvcYNaqL6
Datasheets and current results
[Sorin Jayaweera](mailto:sojayaweera@g.hmc.edu) add your updates into the Assembly doc and/or key results here

2026-10-06
Todo for us:

* VCO tests with new power supplies
* Sofi might have burnt a component… sorry guys bruh :( it was 12 V in
   * Test all of our components separately
      * This evening: tested parts in series with each other
   * Write power in, power out for each; W, A, V limitations
* Frequency identifier: mode data + more calibration
* [not prio] RACON replug on Linde field to get the no-reflections image
* Sorin should show the envelope detector
* VNA workings from Sorin
* [Sofi] finish the parts specs characterization for mixer, splitter, VCO


In the evening: 

* Tested the VCO | VCO + splitter | VCO + splitter + mixer.
* Characterized parts a bit more
* Double-checked, the power into mixer was not too much when Sofi did the jump in the morning


For the future:

* Look into which parts are needed to be characterized / calibrated / otherwise studied more
   * Especially the “preferred input power level” for e.g. mixer


2026-10-05
Tried to set up some tests, and so far failed. The voltage levels really mismatch, or we’re confusing something

Todo:

* Figure out what was wrong with the setup (see the [Assembly ](https://docs.google.com/document/d/1oyG4s8yb2S3KMmJZc6ucHgXtcMmkfcjamAuYq316LBI/edit?tab=t.0) entry for Oct 5, 2026)
* Set up weekly/biweekly team meetings with Prof G?
* Backthink about what was wrong before the meeting tomorrow



2026-10-04
Tested the VCO preliminarily

* Assembled it to be powered by 11.48-11.5 V (V_cc) source, and input voltage to vary from 0.5 V to 10.5 V. Took data into “VCO tests” spreadsheet: [VCO tests](https://docs.google.com/spreadsheets/d/1mfUQSYprS75tbLpbCWUEuA8UbJOdlALKzNK8IqnDMEw/edit?usp=sharing)
* What’s a typical rise time for this? Looked very-very slow… Like, painfully slow, on the order of seconds 
   * Plus, noticeable oscillations of the peak frequency when we were actually taking the data – we think between 2 discrete values? Within 3 MHz
* One cable was bent noticeably, but we tested with it already. Redo?..


2026-10-03
Things that we need to do:

* Figure out if our VCO (CEVAL-055) settles to better than 1% within 400 ns? And how linear is its frequency output? [Prof Gallicchio’s email from 09/29]
* Take more data on the voltage vs frequency for the frequency identifier
* Talk about antenna stuff to Prof Jason – where and what do we start?
* When should we start thinking about FPGAs?


Generally speaking:

* Look into every component in detail, its physical function principles


Did:

* Soldered and preliminarily (with a voltmeter) tested the VCO! Preliminary quick google searches show that it’ll be slower than 400 ns, but we shall see


[break here: figured out how to set up the RACON and receive signal from it; got first setup running, but did not take data or anything like that; a lot of reflection in the radar image of the space; worked on the presentation & presented in colloquium]

2026-09-15

* Took preliminary data in 1.0-1.2 GHz region. Looks like a Bell curve instead of a cosine
* We did calculate the power through the components, but we have likely burnt the mixer, because we confused dBm and power through it… worth retaking data… uh, yeah…



2026-09-13

* Played with the setup. Still need to figure out how the output is correlated with the phase difference and what to expect. Overall, works
* The horn antenna seems to be for a different frequency range; no markings on it?


TODO for 2026-09-14:

* ~~[Sofi] Rearrange notes~~
* [Sofi and whoever wants] Convert the .grc file to transmit from her computer / fix her setup → done, I think it works 
* AI HYPE ( -j)
* [ask Prof Jason] Investigate horn antenna receiving issue
