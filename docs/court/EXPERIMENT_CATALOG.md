# Experiment catalogue
Five are coded, none of the new ones has real results yet.

## 1. Twin Trap (coded)
- **Story:** Tenali asks for two nearly identical lines
- **Characters:** Tenali sets; Raya rules
- **User does:** plays both, same or different
- **Sarvam:** TTS, Saaras
- **Procedure:** speak a and b, compare transcripts
- **Output:** TRAPPED or KEPT
- **Judged by:** words match; ear
- **Can fail when:** Saaras normalises both to one form
- **Twist:** the flatterer calls a collapsed pair flawless
- **Effort:** low

## 2. Whisper Relay (coded)
- **Story:** a message passes round the court
- **Characters:** Tenali; Chitragupta counts rounds
- **User does:** hears each round
- **Sarvam:** TTS, Saaras
- **Procedure:** speak, transcribe, speak the transcript, 3 rounds
- **Output:** round that lost a fact
- **Judged by:** expected tokens
- **Can fail when:** number words read as a miss
- **Twist:** the court gossip was right after all
- **Effort:** low

## 3. Noisy Bazaar (coded)
- **Story:** the witness testifies from the market
- **Characters:** Tenali drags him out
- **User does:** finds where their own ear fails
- **Sarvam:** TTS, Saaras
- **Procedure:** one clip, fixed noise at 20, 10, 5, 0 dB
- **Output:** first failing level
- **Judged by:** expected tokens; ear
- **Can fail when:** white noise is not real street noise
- **Twist:** the judge's ear beats or loses to the scribe
- **Effort:** low

## 4. Translator's Oath (coded)
- **Story:** a translator swears nothing changed
- **Characters:** Raya demands the oath
- **User does:** compares original and spoken
- **Sarvam:** Mayura, TTS, Saaras
- **Procedure:** translate, speak, transcribe, check each stage
- **Output:** stage that broke
- **Judged by:** tokens; bilingual reader
- **Can fail when:** translation rewrites a time correctly in words
- **Twist:** the honest speaker was blamed for the translator
- **Effort:** low

## 5. Witness Lineup (coded)
- **Story:** same words, several witnesses
- **Characters:** Tenali lines them up
- **User does:** picks who stumbled
- **Sarvam:** TTS, Saaras
- **Procedure:** one line per voice or version
- **Output:** failing witnesses
- **Judged by:** tokens; ear
- **Can fail when:** a voice is unavailable to the key
- **Twist:** the grandest witness stumbles
- **Effort:** low

## 6. Regent's Stop (idea)
- **Story:** do and do not orders
- **Characters:** Raya gives urgent orders
- **User does:** says what they would do
- **Sarvam:** TTS, Saaras, Prism
- **Procedure:** negated lines in flat and urgent delivery
- **Output:** action understood
- **Judged by:** ear; Prism as opinion
- **Can fail when:** delivery control not available
- **Twist:** a shout changes nothing, or everything
- **Effort:** medium

## 7. Self-Correcting Witness (idea)
- **Story:** 'at five, no, six'
- **Characters:** Tenali cross-examines
- **User does:** says the final answer
- **Sarvam:** Dictate, Saaras
- **Procedure:** record a correction, compare both listeners
- **Output:** which value survived
- **Judged by:** the speaker's intent
- **Can fail when:** needs user audio and consent
- **Twist:** the witness kept both answers
- **Effort:** medium

## 8. Mixed-Tongue Merchant (idea)
- **Story:** half Tamil, half English bargain
- **Characters:** Tenali bargains
- **User does:** hears prices
- **Sarvam:** TTS, Saaras
- **Procedure:** code-mixed lines with amounts
- **Output:** tokens kept
- **Judged by:** tokens; native ear
- **Can fail when:** spellings differ across scripts
- **Twist:** the price doubled between languages
- **Effort:** low

## 9. Names at the Gate (idea)
- **Story:** guards announce visitors
- **Characters:** Tathacharya insists on titles
- **User does:** types the name heard
- **Sarvam:** TTS, Saaras
- **Procedure:** similar Indian names in pairs
- **Output:** collapsed pairs
- **Judged by:** twin comparison
- **Can fail when:** spelling variants
- **Twist:** the wrong minister is admitted
- **Effort:** low

## 10. Agent on the Stand (idea)
- **Story:** a voice agent answers questions
- **Characters:** Raya questions it
- **User does:** listens for contradictions
- **Sarvam:** Voice Agents, 105B
- **Procedure:** same fact asked three ways
- **Output:** contradictions
- **Judged by:** transcript and ear
- **Can fail when:** setup cost
- **Twist:** Chitragupta quotes its earlier answer
- **Effort:** high
