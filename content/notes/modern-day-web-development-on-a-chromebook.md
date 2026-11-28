# Modern-day web development on a Chromebook

TL;DR: web development is no longer a case of premium device + Linux or macOS.

**Background**

Most web developers I know, or have known in the last 10 years, tend to kit themselves out with a high spec Macbook Pro or PC equivalent. The former is often seen as convenient/reliable but expensive, the latter a bit cheaper but requiring more willingness to get your hands dirty with Linux administration.

I like machines with great build quality, keyboards and decent battery life. I’ve always liked the look and feel of devices such as Pixelbooks and I love the ethos of owning a device that actually improves over time, unlike a conventional experience where things slow down due to OS and software bloat. Over the years, I’ve usually ended up with a company or personal Macbook Pro, but I’ve worked with PCs and Linux too… often with a good degree of success in each case.

Below is my original Friday night thread on trying out a new (for me) approach.

[Original Twitter thread](https://twitter.com/_johangant/status/1289299474586591232)

Most of what I use and need can be summarised as:

- General productivity tools and tools: Office apps/G-Suite, email, cloud storage, chat client, backup solution, web browser for accessing project-related resources: time tracking software, JIRA/Favro/Trello etc.
- Development: docker, Lando, node.js, PHP, MySQL, Redis/memcache, mailhog, chromedriver. Nothing too controversial or surprising there but together they use quite a bit of system resources.
- Access to a myriad of online services and tools such as GitHub/Lab, Circle CI, Docker hub and others.

So with the exception of native or docker based development tools, much of my MBP is yawning by being used as a general office device. My current edition is 2019 with a gargantuan 32GB of RAM, discrete graphics card, i9 intel processor. That’s a serious bit of hardware, albeit with a dreadful keyboard (!), and it’s no secret that docker + macOS does not equal stellar performance even on the most powerful of modern Mac machines. Specced new, with an Apple care support plan… that’s easily £3,000 accounted for… probably a good bit more but let’s stick with £3,000 as a nice round sum.

It’s easy to say you should spend £3,000 on professional equipment and software for maximum build quality, high-quality software + updates and maximum convenience. In truth, it depends on what you’re comfortable managing and your wider technical ecosystem, and it’s fair to say there are other ways to cut the proverbial cake beyond a binary Linux or macOS approach.

(There is Windows but, frankly, the developer experience outside of .NET technology is still so poor in comparison it’s barely worth mentioning and the Surface devices are priced as premium devices so that’s a worst of both worlds.)

So my experiment was based on finding out: could I get stuff done in a credible fashion using some really off the wall or super portable hardware such as a Chromebook or even an iPad/tablet? The short answer is: YES, absolutely. See below for the gist of one way to do it:

**First things first**: if you expected to run all those chunky services on your native device, then you can stop right here.

Demanding system services need higher spec devices + energy consumption, so without a revolutionary new approach or undiscovered physics that’s not going to be realistic. Instead, the premise here is to offload the heavy-duty computation and processing overheads to a flexible, external resource leaving your device free to handle lighter tasks and sip battery electrons like a fine wine rather than quaff it like grog at a beer festival.

Equipment and services you’ll need:

- A device: ideally, low powered + considerably cheaper than a MBP. I used a Chromium OS VM to simulate this bit and save myself buying a Pixelbook Go or iPad + related peripherals.
- A Digital Ocean account.
- VNC client: I used [VNC Viewer](https://chrome.google.com/webstore/detail/vnc%C2%AE-viewer-for-google-ch/iabmpiboiopbgfabjmgeedhcmjenhbla?hl=en)
- SSH client: I used [Secure Shell App for Chrome](https://chrome.google.com/webstore/detail/secure-shell-app/pnhechapfaindjhompbnflcldabbghjo?hl=en)

Install the last two on your device, you’ll need them later.

**Set up a new Droplet on Digital Ocean**

I’m not a heavy user of the service, but it looks to be priced competitively and it’s brimming with guides and cool stuff so I thought I’d start here. We’re going to add the following things to our Droplet:

- VNC server
- SSH server
- Desktop environment (for the pointing and the clicking)
- Browser
- Platform.sh CLI tool
- Docker daemon
- Some kind of IDE… let’s choose the one that’s handiest for Drupal 8 development: PHPStorm.

Here’s a great tutorial I followed to get things started: [https://www.digitalocean.com/community/tutorials/how-to-install-and-configure-vnc-on-ubuntu-18-04](https://www.digitalocean.com/community/tutorials/how-to-install-and-configure-vnc-on-ubuntu-18-04)

It adds a lot of the key things you need plus a lightweight desktop environment in the form of Xfce. You could also pick any of the others… Kde, Gnome, Mate, Cinnamon, Budgie, i3…. whatever your preference might be.

Crucially, it will set up a running VNC service that only permits connections from localhost. To access it, you’ll need to use SSH port forwarding to secure a channel to the box and run the service over that.

I had to tweak my VNC config in */etc/systemd/system/vncserver@.service* so that my resolution was a little bigger.

Once you’re done, open the SSH connection and leave it running. Then open your VNC client and point it at localhost on the port you’re forwarding… enter your VNC password and you should now see a desktop environment like any other Linux desktop environment.

![Image 1 from Modern-day web development on a Chromebook](/assets/notes/modern-day-web-development-on-a-chromebook/image-01.webp)

![Xfce desktop environment running over VNC (L) and Chromium OS running SSH and VNC Client (R)](/assets/notes/modern-day-web-development-on-a-chromebook/image-02.webp)

*Xfce desktop environment running over VNC (L) and Chromium OS running SSH and VNC Client (R)*

The quality and speed will depend on your connection speed, but I found it good enough to work on and evaluate changes in a browser. You can, of course, always run a service like ngrok to tunnel between your native browser and the remotely hosted stack.

I used a separate SSH session to install the things I wanted: docker etc. Then, because my project uses Lando (a docker abstraction layer), and I had added a CLI token to allow me to access my hosting service’s API, I could fetch any application assets and fire up a local instance in a couple of minutes… all working very much in the same way it does on my native MBP, but perhaps even running a little quicker owing to the Linux backend.

![Accessing a Drupal 8 project’s backend within the Droplet](/assets/notes/modern-day-web-development-on-a-chromebook/image-03.webp)

*Accessing a Drupal 8 project’s backend within the Droplet*

You can also use SSH port forwarding to make life a little easier (but also a bit less secure) if you’re connecting to onward services from the Droplet itself.

**The numbers**

So here’s where things are indicative rather than absolute. Let’s take our £3,000 MBP with Apple care. We’ll assume it lasts 5 years before something breaks beyond viable repair or we want a new machine. That’s £600 a year.

Our hybrid approach works out as:

- £849 for a Pixelbook Go with 16GB RAM, i5 processor (a current promotion; it’s £800 for the 8GB model).
- £420 a year for a Digital Ocean Droplet comprising of: £30 a month for a VM with 8GB RAM, 4 CPUs, 60 GB SSD. £5 a month for weekly backups. This service also gives us excellent monitoring, uptime, and options to scale up/down resources to match the kind of work we’re doing. We also have the option to create droplets per-client for better isolation of resources/data and reduce the amount of client data stored in a single place.

So in terms of cash that’s £1269 for Y1, and what remains should stretch for over another 4 years.

At a general level, we seem to be able to achieve a basic comparable return with this approach in comparison to a £3k / 5-year term with a conventional approach / single premium device. With a lesser client device (ex-corporate/refurbished Thinkpad + [CloudReady OS](https://www.neverware.com/#intro)) and less grunt behind the Droplet — we might not need PHPStorm — you could get even more value for your spend.

Some potential other nice things:

- Your local device is significantly less valuable than before: save on a little in insurance costs.
- It’ll be lighter, more portable to carry about and the battery will last longer.
- It’ll be quieter as all the intensive CPU activity happens on the Droplet.
- It’ll get better over time: Chrome OS continually updates and improves rather than the more conventional experience of OS + installed software bloat.
- It’s less centralised: debatable as a desirable quality, but by having more work stored online or in SaaS services we leave less on a single device/single point of failure.

Three big drawbacks I considered:

- Reliance on internet connection. Yes, if you have no external access then you cannot access a remote resource. In reality, between tethering on 4G/5G networks and ubiquitous WiFi in most places you go, this is generally something of a non-issue for most people.
- Technical complexity. Again, this needs a decent working knowledge of Linux services and things like SSH… but it’s not hard to learn and you don’t need a superb level of detail to make this work.
- VNC quality. It’s never going to match refresh rates of a native browser, but it’s a perfectly acceptable experience. If you need native browser access… consider ngrok or creatively expose your development site so you can access it from your local device.

Of course, this approach won’t be to everyone’s liking or needs, but what I’m driving at is that it is perfectly viable and proved to be an interesting subject to look into in more depth.

I don’t think I can see everyone turning up to work, plugging in a smartphone or tablet into a dock, and working directly on a cloud platform just yet… but in principle, the technology and cost model is there to allow it.

Will I try it myself in the near future? Yes, I think I would, at least for a few months.
