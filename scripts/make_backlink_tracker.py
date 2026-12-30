import csv

rows = [
    # Directory, Tier, URL, Category, DR, Dofollow, Submission Date, Status, Live URL, Backlink Verified, Positioning Variant Used, Tags Used, Account Email, Notes
    ["IndiaMART", "Local B2B", "https://www.indiamart.com/company/50497338/nevisan.html", "Business listing", "", "Unknown", "2026-12-29", "Live", "https://www.indiamart.com/company/50497338/nevisan.html", "No", "Profile", "", "", "Profile live under D.J. Trading. Company description fixed 2026-12-29 (PCOS claim removed, 499 framing, FSSAI numbers, research link). Product prices on public page still 200/pack: update to 499 in seller dashboard."],
    ["JustDial", "Local Business", "https://www.justdial.com/Guwahati/Nevisan-Tea-Opposite-Astc-Bus-Stand-Paltan-Bazaar/9999PX361-X361-261013173600-U9X4_BZDET", "Business listing", "", "Unknown", "", "Live", "https://www.justdial.com/Guwahati/Nevisan-Tea-Opposite-Astc-Bus-Stand-Paltan-Bazaar/9999PX361-X361-261013173600-U9X4_BZDET", "No", "Local", "", "", "Several category listings live. Verify address/phone and website link."],
    ["LinkedIn Company", "Profile", "https://www.linkedin.com/company/nevisantea/", "Profile", "", "Nofollow", "", "Live", "https://www.linkedin.com/company/nevisantea/", "No", "Profile", "", "", "Profile links nevisan.in. Nofollow but drives referral traffic and brand entity."],
    ["Instagram", "Profile", "https://www.instagram.com/nevisan.tea/", "Profile", "", "Nofollow", "", "Live", "https://www.instagram.com/nevisan.tea/", "No", "Profile", "", "", "Profile bio links nevisan.in. Nofollow."],
    ["YouTube", "Profile", "https://www.youtube.com/@nevisantea", "Profile", "", "Nofollow", "", "Live", "https://www.youtube.com/@nevisantea", "No", "Profile", "", "", "Brand intro video links nevisan.in with UTM."],
    ["Facebook", "Profile", "https://www.facebook.com/nevisantea", "Profile", "", "Nofollow", "", "Live", "https://www.facebook.com/nevisantea", "No", "Profile", "", "", "Page live, posts link nevisan.in."],
    ["GitHub", "Profile", "https://github.com/nishantjainjain3-glitch/nevisan-website", "Profile", "", "Nofollow", "2026-12-29", "Live", "https://github.com/nishantjainjain3-glitch/nevisan-website", "No", "Profile", "tea, assam-tea, green-tea, ecommerce, static-website", "", "Homepage set to https://nevisan.in, topics added, README links live site."],
    ["Reddit r/IMadeThis", "Community", "https://reddit.com/r/IMadeThis/comments/1truzea/i_launched_an_organic_singleorigin_tea_brand_from", "Community post", "", "Nofollow", "", "Live", "https://reddit.com/r/IMadeThis/comments/1truzea/i_launched_an_organic_singleorigin_tea_brand_from", "No", "Community", "", "", "Launch post live, links nevisan.in."],
    ["Reddit r/herbalism", "Community", "https://reddit.com/r/herbalism/", "Community mention", "", "Nofollow", "", "Live", "https://reddit.com/r/herbalism/", "No", "Community", "", "", "Genuine mentions in threads. Keep 90/10 helpful ratio."],
    ["Substack", "Profile & Content", "https://substack.com/", "Newsletter", "", "Yes", "", "Draft", "", "", "Profile", "", "", "First issue: research library launch. Draft ready. Needs account."],
    ["SlideShare", "Profile & Content", "https://www.slideshare.net/upload", "Content upload", "", "Yes", "", "Draft", "", "", "Profile", "", "", "Upload ingredient research summary deck. Needs account."],
    ["Sulekha", "Local Business", "https://www.sulekha.com/", "Business listing", "", "Unknown", "", "Draft", "", "", "Local", "", "", "Create business listing for Mahabir Enterprise / Nevisan Tea, Guwahati."],
    ["Hotfrog India", "Local Business", "https://www.hotfrog.in/", "Business listing", "", "Unknown", "", "Draft", "", "", "Local", "", "", "Free business listing."],
    ["Quora", "Community", "https://www.quora.com/", "Q&A", "", "Nofollow", "", "Draft", "", "", "Community", "", "", "Answer tea questions helpfully; link research pages where genuinely relevant."],
    ["Crunchbase", "Profile", "https://www.crunchbase.com/", "Company profile", "", "Nofollow", "", "Draft", "", "", "Profile", "", "", "Create Mahabir Enterprise / Nevisan company profile."],
    ["Pinterest", "Profile", "https://www.pinterest.com/", "Profile", "", "Nofollow", "", "Draft", "", "", "Profile", "", "", "Tea aesthetic boards linking product and journal pages."],
    ["Best-tea roundup outreach", "Listicle Outreach", "", "Editorial backlink", "", "Yes", "", "Draft", "", "", "Outreach", "", "", "Email 5-10 DR 40+ tea/food/lifestyle bloggers with the outreach draft. Offer 50g samples."],
    ["PRLog", "Press Release", "https://www.prlog.org/", "Press release", "", "Yes", "", "Draft", "", "", "Press", "", "", "Announce the ingredient-research library launch."],
    ["OpenPR", "Press Release", "https://www.openpr.com/", "Press release", "", "Unknown", "", "Draft", "", "", "Press", "", "", "Same release as PRLog, varied copy."],
    ["Scoop.it", "Bookmarking", "https://www.scoop.it/", "Bookmark", "", "Unknown", "", "Draft", "", "", "Profile", "", "", "Curate research library page."],
    ["Diigo", "Bookmarking", "https://www.diigo.com/", "Bookmark", "", "Unknown", "", "Draft", "", "", "Profile", "", "", "Bookmark research library page."],
]

with open("backlink-tracker.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Directory", "Tier", "URL", "Category", "DR", "Dofollow", "Submission Date", "Status", "Live URL", "Backlink Verified", "Positioning Variant Used", "Tags Used", "Account Email", "Notes"])
    w.writerows(rows)

print("wrote", len(rows), "rows")
