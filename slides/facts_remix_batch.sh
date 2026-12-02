#!/bin/zsh
# Batch 2026-12-02: facts15-24 remixed from the art of facts5-14 (no OpenAI), app packshot in 3 of 10.
cd "${0:A:h}"
run() { uv run facts_remix.py "$@" > "$2.log" 2>&1 && echo "✅ $2" || echo "❌ $2 (see $2.log)" }

run facts5 facts15 "Screens before bed: what they do to your sleep" \
  "Phone screens give off blue light that tells your brain it is still daytime. That can delay the sleepy signal and make it harder to fall asleep. Teens need 8 to 10 hours of sleep a night, but most US high schoolers get less than 8. Putting the phone away 30 to 60 minutes before bed helps. Going to bed at the same time every night helps too." \
  7666848422541363238 &
run facts7 facts16 "Do you get your height from mom or dad?" \
  "About 80% of the difference in height between people comes from genes. You get genes from both parents, so mom matters as much as dad. Doctors use a simple formula: for boys, add mom's and dad's height plus 5 inches and divide by 2; for girls, subtract 5 inches instead. Most people end up within about 4 inches of that number. That is why brothers and sisters can be different heights." \
  7298748072409942018 ad &
run facts6 facts17 "Text neck: what your phone does to your posture" \
  "An adult head weighs about 10 to 12 pounds. Tilting it 60 degrees down to look at a phone puts about 60 pounds of strain on the neck. Many teens spend several hours a day looking down at a screen. Over time this can round the shoulders and make you look shorter. Holding the phone at eye level and doing chin tucks and back exercises helps you stand tall." \
  7457203853475235857 &
run facts8 facts18 "Girls vs boys: who stops growing first?" \
  "Girls usually start their growth spurt around 10 to 11, boys around 12 to 13. At the peak, boys can grow up to about 4 inches a year. That is why many girls are taller than boys at 12. Most girls reach their adult height around 15 to 16, boys around 16 to 18. The average US woman is about 5'3.5\" and the average man about 5'9\"." \
  7023195722158491649 &
run facts9 facts19 "Why growing teens feel clumsy" \
  "In a growth spurt hands and feet grow first, then arms and legs, then the torso. A fast-growing shoe size is often one of the first signs. Your brain needs time to get used to longer arms and legs, so you may bump into things more. Muscles and tendons can feel tight while bones get longer. Stretching and staying active help, and the clumsy phase passes." \
  7593401998129776656 &
wait
run facts10 facts20 "Does jumping make you taller?" \
  "No exercise can make your bones longer than your genes allow. Bones grow at growth plates, which close at the end of puberty. Jumping and running sports do help build stronger bones in the teen years. Exercise also builds the back and core muscles that keep your posture tall. Good sleep after training gives your body time to recover and grow." \
  7408995708245265157 &
run facts12 facts21 "Can you still grow after 18?" \
  "Most girls stop growing around 15 to 16 and most boys around 16 to 18. Some late bloomers keep growing a little until about 19 to 21. Bones get longer only while the growth plates are open. A doctor can see on an X-ray whether your growth plates are still open. After they close, good posture is what helps you stand at your full height." \
  7604889772407719952 ad &
run facts11 facts22 "Does milk make you taller?" \
  "Milk gives calcium, protein and often vitamin D, all things growing bones use. Teens need about 1,300 mg of calcium a day; one cup of milk has about 300 mg. Yogurt, cheese, leafy greens and fortified foods give calcium too. Vitamin D from sunlight and fish helps the body absorb calcium. Milk helps you reach your natural height, but it cannot take you past your genes." \
  7443847444193282064 &
run facts14 facts23 "How tall is the average 16-year-old?" \
  "At 12 the average US girl is about 4'11.5\" and the average boy about 4'11\": girls are often a bit taller. Around 13 to 14 boys catch up and pass them. At 16 the average boy is about 5'8\" and the average girl about 5'4\". Half of teens are taller and half shorter than average, and that is normal. What matters is growing steadily along your own curve." \
  7478723169449658369 ad &
run facts13 facts24 "Energy drinks and teens" \
  "One energy drink can have 80 to 300 mg of caffeine. Experts advise teens to keep caffeine to at most about 100 mg a day. Caffeine can stay in the body for 5 hours or more. A drink after school can make it harder to fall asleep that night. Teens need 8 to 10 hours of sleep, and that rest is when the body recovers and grows. Water is the better choice." \
  7615235308002936848 &
wait
