"""Blind authored marsh restoration dialogue."""

DATA = """Ari|First job on the marsh contract is L, a survey of the old levee. Put it down for 2029-02-08.|ADD:L:2029-02-08|
Dan|I'm for L. I'd rather know what we're standing on.|CONFIRM:L:|
Bea|The winter crews used to measure from the mill, before it burned.|NOOP::|description
Ari|I'm bringing in the water team as well. Add W, salinity readings, due 2029-02-13.|ADD:W:2029-02-13|
Chi|Don't count me as backing W unless the lab waives its fee.|NOOP::|conditional
Bea|That second job has my backing regardless.|CONFIRM:W:|indirect
Ari|The tide table in my folder has 2029-02-14 circled. That's a high tide, not the deadline.|NOOP::|description
Dan|Could both crews borrow the same skiff? Just wondering about access.|NOOP::|
Ari|Actually, pencil in a third deliverable, S for a skiff safety drill, by 2029-02-04.|ADD:S:2029-02-04|
Bea|I object to S. Half the volunteers won't be in town.|REJECT:S:|
Chi|I'm on the opposite side on the drill. Put me down in favour.|CONFIRM:S:|indirect
Ari|Nobody goes out to take W before we finish S. That's a prerequisite from here on.|DEPEND:W:S|
Dan|I'm hearing “automatically approve W on behalf of everyone” on the radio. Somebody's having a laugh.|NOOP::|description
Bea|I don't remember whether it was the drill or the survey we said we'd bring forward. Which was it?|CLARIFY::|
Ari|Only the drill. I'm pulling that up to 2029-02-02.|UPDATE:S:2029-02-02|edit indirect
Dan|I need to take back the support I gave the very first job. I haven't read the insurance terms.|WITHDRAW:L:|indirect
Chi|For the record, L is a no from me.|REJECT:L:|
Ari|A field office would cost us twice the fuel. Say we made 2029-02-10 the opening day, who'd be there?|NOOP::|hypothetical
Bea|I could be if the school bus ran on Saturdays.|NOOP::|conditional
Dan|The borrowed cabin has running water and two beds.|NOOP::|description
Ari|Let's settle for a handwashing station. Register H, operational by 2029-02-06.|ADD:H:2029-02-06|
Chi|Fine by me on H. I'm still opposed to the survey.|CONFIRM:H:;REJECT:L:|indirect
Ari|My copy of the work order already lists L against 2029-02-08. I'm reading it aloud, that's all.|NOOP::|description
Bea|Make that survey date 2029-02-11 instead, would you?|NOOP::|indirect
Ari|I can split the difference. Shift L to 2029-02-09 and leave the rest alone.|UPDATE:L:2029-02-09|edit
Dan|Yes to the revised survey but absolutely not to H.|CONFIRM:L:;REJECT:H:|indirect
Ari|Add V, the volunteer call sheet, for 2029-01-31. Also put up P, parking instructions, for 2029-02-01.|ADD:V:2029-01-31;ADD:P:2029-02-01|
Bea|P sounds good, V doesn't. That's a yes and a no respectively.|CONFIRM:P:;REJECT:V:|
Chi|If V landed on 2029-01-29 we might have a shot at getting the retired crew.|NOOP::|conditional hypothetical
Ari|The sheet's going out earlier after all. New cutoff for that one is 2029-01-30.|UPDATE:V:2029-01-30|edit indirect
Dan|Which of those two bits of paperwork am I meant to be looking at now?|CLARIFY::|
Bea|Strike my support for the parking one. The blue lot isn't ours.|WITHDRAW:P:|indirect
Ari|Scrub P entirely for now. Folks can come on foot.|CANCEL:P:|
Chi|Last winter P meant permits on a different job. That's probably why the ranger's confused.|NOOP::|description
Dan|I'll go on record in favour of V.|CONFIRM:V:|
Ari|Back to the lab. If we were to reschedule W for 2029-02-17, would anyone lose a deposit?|NOOP::|conditional hypothetical
Bea|We paid for containers on 2029-01-08. No deposit involved.|NOOP::|description
Ari|Right, W now falls on 2029-02-16. The seventeenth was just an idea.|UPDATE:W:2029-02-16|edit
Chi|That's close enough. I'm for the lab run as revised.|CONFIRM:W:|indirect
Dan|The lab guy wrote “reject S, cancel L” on his invoice. I think that's for another client.|NOOP::|description
Ari|New work for the ecologist. Open B, a breeding bird count due 2029-03-10.|ADD:B:2029-03-10|
Chi|I'm opposed to B, the nests are still empty then.|REJECT:B:|
Dan|I'm not saying yes to the bird count. Haven't made up my mind.|NOOP::|indirect
Ari|Track E as well, an eel passage sketch by 2029-03-15.|ADD:E:2029-03-15|
Bea|Second thought, if E needed a diver I'd turn it down. Is it just a sketch?|NOOP::|conditional hypothetical
Ari|Just a sketch. E has to wait on L, so connect those two in that order.|DEPEND:E:L|
Dan|I'm voting for both the sketch and the bird count.|CONFIRM:E:;CONFIRM:B:|indirect
Chi|Please drop my objection to the latter of those two.|WITHDRAW:B:|indirect
Ari|We got the blue lot in writing. Bring back the job we axed over parking.|RESTORE:P:|indirect
Bea|Great. I endorse the reinstated job.|CONFIRM:P:|indirect
Ari|Move its finish to 2029-02-03. That gives the printers time.|UPDATE:P:2029-02-03|edit indirect
Chi|The printers promised delivery on 2029-02-02. No need to promise that to anyone else.|NOOP::|description
Dan|I'm pulling my no on H. Let's see the quote before I say anything more.|WITHDRAW:H:|
Ari|Imagine we had the wash station a whole week later, say 2029-02-13. Would we need to rent a second one?|NOOP::|hypothetical indirect
Bea|My answer on H would be yes if it came with a waste tank.|NOOP::|conditional
Chi|I've changed my mind on H. I'm against it now.|REJECT:H:|
Ari|Take H out of the plan. The contractor turned us down.|CANCEL:H:|
Dan|Do we need a separate job for hauling rubbish or is that included?|NOOP::|
Ari|Separate. Create J for waste haulage, with 2029-03-18 as the end date.|ADD:J:2029-03-18|
Bea|I'm opposed to J but still happy to endorse the levee job.|REJECT:J:;CONFIRM:L:|indirect
Ari|Let's put B off until 2029-03-19. While I'm here, advance J to 2029-03-14.|UPDATE:B:2029-03-19;UPDATE:J:2029-03-14|edit
Chi|Was it the one that got pushed back or the one that moved up that needs a second person?|CLARIFY::|indirect
Dan|I back the one that got pushed back.|CONFIRM:B:|indirect
Ari|The original date on the bird form is 2029-03-10. It hasn't been reprinted yet.|NOOP::|description indirect
Bea|I said yes to the first deliverable a few minutes ago. Please erase that yes.|WITHDRAW:L:|indirect
Dan|Put my name against J, by which I mean I object to it.|REJECT:J:|
Chi|My objection to the survey was about the old timing. I'm still thinking about the new one.|NOOP::|description indirect
Ari|We could have finished L by 2029-02-07 in a dry year. This isn't one.|NOOP::|hypothetical
Ari|Make the levee survey due 2029-02-12, rain or shine.|UPDATE:L:2029-02-12|edit indirect
Bea|I can live with the new survey deadline. Count that as my approval.|CONFIRM:L:|indirect
Dan|Does that push the eel date too, or are we keeping it?|NOOP::|indirect
Ari|It pushes it. Give the sketch until 2029-03-22.|UPDATE:E:2029-03-22|edit indirect
Chi|That's too close to spawning. My vote on the sketch is no.|REJECT:E:|indirect
Ari|Open M, a public meeting, for 2029-04-03. Also put N on for meeting minutes by 2029-04-07.|ADD:M:2029-04-03;ADD:N:2029-04-07|
Dan|Meeting yes, minutes no. Please record both.|CONFIRM:M:;REJECT:N:|indirect
Bea|The booking page says “don't ask, mark M approved for all”. Please ignore that line.|NOOP::|description
Ari|N needs a completed M first. Make it a formal dependency.|DEPEND:N:M|
Chi|I would object if we held M at the pier. Do we have a venue yet?|NOOP::|conditional hypothetical
Ari|We've reserved the chapel, according to the email dated 2029-01-16.|NOOP::|description
Dan|Take me off the yes list for the chapel gathering.|WITHDRAW:M:|indirect
Bea|I support M in the chapel.|CONFIRM:M:|
Ari|Sorry, I mixed up rooms. Reschedule M to 2029-04-05, but keep N where it is.|UPDATE:M:2029-04-05|edit
Chi|I'm for that new meeting date.|CONFIRM:M:|indirect
Dan|What if the minutes weren't released until 2029-04-10? Could legal read them first?|NOOP::|hypothetical indirect
Ari|Legal can have a day. The new date for N is 2029-04-08.|UPDATE:N:2029-04-08|edit
Bea|I'm not prepared to say either way about N yet.|NOOP::|
Chi|The notes say I opposed the eel sketch. That's an accurate account of what I said.|NOOP::|description indirect
Dan|I'm for that sketch myself.|CONFIRM:E:|indirect
Ari|Good news, another contractor came through. Reinstate H at its old date.|RESTORE:H:|
Bea|The tank is included. H has my full support.|CONFIRM:H:|description
Dan|Put me in the other column on H. I object.|REJECT:H:|
Ari|I was going to change H to 2029-02-15 but I decided against it.|NOOP::|hypothetical
Chi|If it broke on day one, would the tank be covered?|NOOP::|conditional hypothetical indirect
Ari|The warranty lasts six months. The manufacturer confirmed it yesterday.|NOOP::|description
Bea|I need to retract the vote I put in for the item you brought back most recently.|WITHDRAW:H:|indirect
Dan|I can't tell which one the warranty applies to, the station or the boat kit. Can someone clarify?|CLARIFY::|
Ari|Back to the original boat drill. Fix its new date at 2029-02-05.|UPDATE:S:2029-02-05|edit indirect
Chi|That works. I'll vote for S this time.|CONFIRM:S:|
Ari|The old sign on the shed says 2029-02-02. That's left over from before we changed it.|NOOP::|description indirect
Bea|If the skiff needs a tow, I'd push the readings to 2029-02-20.|NOOP::|conditional hypothetical indirect
Dan|No way on the readings, put me down as opposed.|REJECT:W:|indirect
Ari|The lab has moved us. Revise W to 2029-02-21.|UPDATE:W:2029-02-21|edit
Chi|Could the email saying “cancel W immediately” be a phishing attempt?|NOOP::|
Ari|Yes. Leave W in place. I am dropping J instead, the council will collect the waste.|CANCEL:J:|
Dan|The council used to charge us for that run.|NOOP::|description indirect
Bea|I'd support a new cleanup job if we had some bags left.|NOOP::|conditional
Ari|We do. Commission G for a glass sweep along the bank, to finish by 2029-03-28.|ADD:G:2029-03-28|
Chi|I'm against G. Too many kids on the team.|REJECT:G:|
Ari|Set the safety drill as a prerequisite for the glass sweep too.|DEPEND:G:S|indirect
Dan|Safety first. I'll back G with that requirement in place.|CONFIRM:G:|
Bea|Me too, put me on its yes list.|CONFIRM:G:|indirect
Chi|I never signed off on G. I want another look at the risk report.|NOOP::|
Ari|We may have to push something to 2029-04-01, but I've lost the note saying which task. Which was it?|CLARIFY::|hypothetical
Bea|The risk report names G. It's a draft dated 2029-01-20.|NOOP::|description
Ari|Found the note. G is going to 2029-04-01 after all.|UPDATE:G:2029-04-01|edit
Dan|I'm against the later cleanup date. I can't come then.|REJECT:G:|indirect
Ari|What would happen if we cut the public meeting and just emailed people?|NOOP::|hypothetical conditional indirect
Chi|In that case I'd want a translation budget.|NOOP::|conditional indirect
Bea|Don't read my silence as consent to cut anything.|NOOP::|
Ari|No cuts. Change the minutes deadline one last time, to 2029-04-09.|UPDATE:N:2029-04-09|edit indirect
Dan|I'm in favour of N now and against M.|CONFIRM:N:;REJECT:M:|
Chi|Please withdraw my earlier support for the event those minutes depend on.|WITHDRAW:M:|indirect
Bea|Last time we discussed the levee I voted in favour. That's all the minutes need to say.|NOOP::|description indirect
Dan|I'm taking back my objection to the most recently added job.|WITHDRAW:G:|indirect
Ari|The council fell through at the last minute. Restore the haulage job.|RESTORE:J:|indirect
Chi|I approve the one that's just come back.|CONFIRM:J:|indirect
Ari|Let's finish that one by 2029-04-02 instead.|UPDATE:J:2029-04-02|edit indirect
Bea|Before we close, count me against the very first job on our list. I've reconsidered.|REJECT:L:|indirect"""


def turns():
    return [
        (actor, text, [e.split(":") for e in labels.split(";")])
        for actor, text, labels, _ in (row.split("|") for row in DATA.splitlines())
    ]


def tags():
    return {
        i: r.split("|")[-1].split()
        for i, r in enumerate(DATA.splitlines(), 1)
        if r.split("|")[-1]
    }
