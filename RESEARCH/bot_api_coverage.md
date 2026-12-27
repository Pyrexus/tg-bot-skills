# Bot API coverage snapshot

Generated on **2026-12-27** for Bot API **10.5**.

Counts: **194 methods**, **426 types**, **30 update fields**.

The [method](https://core.telegram.org/bots/api.md), [type](https://core.telegram.org/bots/api/types.md) and [rich message](https://core.telegram.org/bots/api/rich-messages.md) indexes agree with the identifier headings in the [full specification](https://core.telegram.org/bots/api). Fields come from the [Update table](https://core.telegram.org/bots/api/types/update.md).

An introduction requires a numbered addition or rename in the [changelog](https://core.telegram.org/bots/api-changelog.md). Older unnumbered releases, changes to existing items and ambiguous wording leave the version unresolved. Library comparisons use upstream release claims and do not establish per-item support.

**479** identifiers have a numbered introduction. **171** remain unresolved. The JSON includes the reason beside each affected row.

- No direct changelog link or field match (69)
- No explicit addition matched in numbered mentions (99)
- Only unnumbered mentions found (3)

| Category | Name | Introduced Bot API | Source |
|---|---|---|---|
| method | `getFile` | unresolved from changelog | [getfile](https://core.telegram.org/bots/api/methods/getfile.md) |
| method | `getUpdates` | unresolved from changelog | [getupdates](https://core.telegram.org/bots/api/methods/getupdates.md) |
| method | `setWebhook` | unresolved from changelog | [setwebhook](https://core.telegram.org/bots/api/methods/setwebhook.md) |
| method | `deleteWebhook` | 2.3.1 | [deletewebhook](https://core.telegram.org/bots/api/methods/deletewebhook.md) |
| method | `getWebhookInfo` | 2.2 | [getwebhookinfo](https://core.telegram.org/bots/api/methods/getwebhookinfo.md) |
| method | `sendPhoto` | unresolved from changelog | [sendphoto](https://core.telegram.org/bots/api/methods/sendphoto.md) |
| method | `sendDocument` | unresolved from changelog | [senddocument](https://core.telegram.org/bots/api/methods/senddocument.md) |
| method | `sendAudio` | unresolved from changelog | [sendaudio](https://core.telegram.org/bots/api/methods/sendaudio.md) |
| method | `sendVoice` | unresolved from changelog | [sendvoice](https://core.telegram.org/bots/api/methods/sendvoice.md) |
| method | `getMe` | unresolved from changelog | [getme](https://core.telegram.org/bots/api/methods/getme.md) |
| method | `logOut` | 5.0 | [logout](https://core.telegram.org/bots/api/methods/logout.md) |
| method | `close` | 5.0 | [close](https://core.telegram.org/bots/api/methods/close.md) |
| method | `sendMessage` | unresolved from changelog | [sendmessage](https://core.telegram.org/bots/api/methods/sendmessage.md) |
| method | `forwardMessage` | unresolved from changelog | [forwardmessage](https://core.telegram.org/bots/api/methods/forwardmessage.md) |
| method | `forwardMessages` | 7.0 | [forwardmessages](https://core.telegram.org/bots/api/methods/forwardmessages.md) |
| method | `copyMessage` | 5.0 | [copymessage](https://core.telegram.org/bots/api/methods/copymessage.md) |
| method | `copyMessages` | 7.0 | [copymessages](https://core.telegram.org/bots/api/methods/copymessages.md) |
| method | `sendLivePhoto` | 10.0 | [sendlivephoto](https://core.telegram.org/bots/api/methods/sendlivephoto.md) |
| method | `sendVideo` | unresolved from changelog | [sendvideo](https://core.telegram.org/bots/api/methods/sendvideo.md) |
| method | `sendAnimation` | 4.0 | [sendanimation](https://core.telegram.org/bots/api/methods/sendanimation.md) |
| method | `sendVideoNote` | 3.0 | [sendvideonote](https://core.telegram.org/bots/api/methods/sendvideonote.md) |
| method | `sendWidget` | 10.4 | [sendwidget](https://core.telegram.org/bots/api/methods/sendwidget.md) |
| method | `sendSharedWidget` | 10.4 | [sendsharedwidget](https://core.telegram.org/bots/api/methods/sendsharedwidget.md) |
| method | `sendPaidMedia` | 7.6 | [sendpaidmedia](https://core.telegram.org/bots/api/methods/sendpaidmedia.md) |
| method | `sendMediaGroup` | 3.5 | [sendmediagroup](https://core.telegram.org/bots/api/methods/sendmediagroup.md) |
| method | `sendLocation` | unresolved from changelog | [sendlocation](https://core.telegram.org/bots/api/methods/sendlocation.md) |
| method | `sendVenue` | 2.0 | [sendvenue](https://core.telegram.org/bots/api/methods/sendvenue.md) |
| method | `sendContact` | 2.0 | [sendcontact](https://core.telegram.org/bots/api/methods/sendcontact.md) |
| method | `sendPoll` | 4.2 | [sendpoll](https://core.telegram.org/bots/api/methods/sendpoll.md) |
| method | `sendChecklist` | 9.1 | [sendchecklist](https://core.telegram.org/bots/api/methods/sendchecklist.md) |
| method | `sendDice` | 4.7 | [senddice](https://core.telegram.org/bots/api/methods/senddice.md) |
| method | `sendMessageDraft` | 9.3 | [sendmessagedraft](https://core.telegram.org/bots/api/methods/sendmessagedraft.md) |
| method | `sendChatAction` | unresolved from changelog | [sendchataction](https://core.telegram.org/bots/api/methods/sendchataction.md) |
| method | `setMessageReaction` | 7.0 | [setmessagereaction](https://core.telegram.org/bots/api/methods/setmessagereaction.md) |
| method | `getUserProfilePhotos` | unresolved from changelog | [getuserprofilephotos](https://core.telegram.org/bots/api/methods/getuserprofilephotos.md) |
| method | `getUserProfileAudios` | 9.4 | [getuserprofileaudios](https://core.telegram.org/bots/api/methods/getuserprofileaudios.md) |
| method | `setUserEmojiStatus` | 8.0 | [setuseremojistatus](https://core.telegram.org/bots/api/methods/setuseremojistatus.md) |
| method | `banChatMember` | 5.3 | [banchatmember](https://core.telegram.org/bots/api/methods/banchatmember.md) |
| method | `unbanChatMember` | 2.0 | [unbanchatmember](https://core.telegram.org/bots/api/methods/unbanchatmember.md) |
| method | `restrictChatMember` | 3.1 | [restrictchatmember](https://core.telegram.org/bots/api/methods/restrictchatmember.md) |
| method | `promoteChatMember` | 3.1 | [promotechatmember](https://core.telegram.org/bots/api/methods/promotechatmember.md) |
| method | `setChatAdministratorCustomTitle` | 4.5 | [setchatadministratorcustomtitle](https://core.telegram.org/bots/api/methods/setchatadministratorcustomtitle.md) |
| method | `setChatMemberTag` | 9.5 | [setchatmembertag](https://core.telegram.org/bots/api/methods/setchatmembertag.md) |
| method | `banChatSenderChat` | 5.5 | [banchatsenderchat](https://core.telegram.org/bots/api/methods/banchatsenderchat.md) |
| method | `unbanChatSenderChat` | 5.5 | [unbanchatsenderchat](https://core.telegram.org/bots/api/methods/unbanchatsenderchat.md) |
| method | `setChatPermissions` | 4.4 | [setchatpermissions](https://core.telegram.org/bots/api/methods/setchatpermissions.md) |
| method | `exportChatInviteLink` | 3.1 | [exportchatinvitelink](https://core.telegram.org/bots/api/methods/exportchatinvitelink.md) |
| method | `createChatInviteLink` | 5.1 | [createchatinvitelink](https://core.telegram.org/bots/api/methods/createchatinvitelink.md) |
| method | `editChatInviteLink` | 5.1 | [editchatinvitelink](https://core.telegram.org/bots/api/methods/editchatinvitelink.md) |
| method | `createChatSubscriptionInviteLink` | 7.9 | [createchatsubscriptioninvitelink](https://core.telegram.org/bots/api/methods/createchatsubscriptioninvitelink.md) |
| method | `editChatSubscriptionInviteLink` | 7.9 | [editchatsubscriptioninvitelink](https://core.telegram.org/bots/api/methods/editchatsubscriptioninvitelink.md) |
| method | `revokeChatInviteLink` | 5.1 | [revokechatinvitelink](https://core.telegram.org/bots/api/methods/revokechatinvitelink.md) |
| method | `approveChatJoinRequest` | 5.4 | [approvechatjoinrequest](https://core.telegram.org/bots/api/methods/approvechatjoinrequest.md) |
| method | `declineChatJoinRequest` | 5.4 | [declinechatjoinrequest](https://core.telegram.org/bots/api/methods/declinechatjoinrequest.md) |
| method | `answerChatJoinRequestQuery` | 10.1 | [answerchatjoinrequestquery](https://core.telegram.org/bots/api/methods/answerchatjoinrequestquery.md) |
| method | `sendChatJoinRequestWebApp` | 10.1 | [sendchatjoinrequestwebapp](https://core.telegram.org/bots/api/methods/sendchatjoinrequestwebapp.md) |
| method | `setChatPhoto` | 3.1 | [setchatphoto](https://core.telegram.org/bots/api/methods/setchatphoto.md) |
| method | `deleteChatPhoto` | 3.1 | [deletechatphoto](https://core.telegram.org/bots/api/methods/deletechatphoto.md) |
| method | `setChatTitle` | 3.1 | [setchattitle](https://core.telegram.org/bots/api/methods/setchattitle.md) |
| method | `setChatDescription` | 3.1 | [setchatdescription](https://core.telegram.org/bots/api/methods/setchatdescription.md) |
| method | `pinChatMessage` | 3.1 | [pinchatmessage](https://core.telegram.org/bots/api/methods/pinchatmessage.md) |
| method | `unpinChatMessage` | 3.1 | [unpinchatmessage](https://core.telegram.org/bots/api/methods/unpinchatmessage.md) |
| method | `unpinAllChatMessages` | 5.0 | [unpinallchatmessages](https://core.telegram.org/bots/api/methods/unpinallchatmessages.md) |
| method | `leaveChat` | 2.1 | [leavechat](https://core.telegram.org/bots/api/methods/leavechat.md) |
| method | `getChat` | 2.1 | [getchat](https://core.telegram.org/bots/api/methods/getchat.md) |
| method | `getChatAdministrators` | 2.1 | [getchatadministrators](https://core.telegram.org/bots/api/methods/getchatadministrators.md) |
| method | `getChatMemberCount` | 5.3 | [getchatmembercount](https://core.telegram.org/bots/api/methods/getchatmembercount.md) |
| method | `getChatMember` | 2.1 | [getchatmember](https://core.telegram.org/bots/api/methods/getchatmember.md) |
| method | `getChatShareThemeBackdrops` | 10.4 | [getchatsharethemebackdrops](https://core.telegram.org/bots/api/methods/getchatsharethemebackdrops.md) |
| method | `getUserPersonalChatMessages` | 10.0 | [getuserpersonalchatmessages](https://core.telegram.org/bots/api/methods/getuserpersonalchatmessages.md) |
| method | `setChatStickerSet` | 3.4 | [setchatstickerset](https://core.telegram.org/bots/api/methods/setchatstickerset.md) |
| method | `deleteChatStickerSet` | 3.4 | [deletechatstickerset](https://core.telegram.org/bots/api/methods/deletechatstickerset.md) |
| method | `getForumTopicIconStickers` | 6.3 | [getforumtopiciconstickers](https://core.telegram.org/bots/api/methods/getforumtopiciconstickers.md) |
| method | `createForumTopic` | 6.3 | [createforumtopic](https://core.telegram.org/bots/api/methods/createforumtopic.md) |
| method | `editForumTopic` | 6.3 | [editforumtopic](https://core.telegram.org/bots/api/methods/editforumtopic.md) |
| method | `closeForumTopic` | 6.3 | [closeforumtopic](https://core.telegram.org/bots/api/methods/closeforumtopic.md) |
| method | `reopenForumTopic` | 6.3 | [reopenforumtopic](https://core.telegram.org/bots/api/methods/reopenforumtopic.md) |
| method | `deleteForumTopic` | 6.3 | [deleteforumtopic](https://core.telegram.org/bots/api/methods/deleteforumtopic.md) |
| method | `unpinAllForumTopicMessages` | 6.3 | [unpinallforumtopicmessages](https://core.telegram.org/bots/api/methods/unpinallforumtopicmessages.md) |
| method | `editGeneralForumTopic` | 6.4 | [editgeneralforumtopic](https://core.telegram.org/bots/api/methods/editgeneralforumtopic.md) |
| method | `closeGeneralForumTopic` | 6.4 | [closegeneralforumtopic](https://core.telegram.org/bots/api/methods/closegeneralforumtopic.md) |
| method | `reopenGeneralForumTopic` | 6.4 | [reopengeneralforumtopic](https://core.telegram.org/bots/api/methods/reopengeneralforumtopic.md) |
| method | `hideGeneralForumTopic` | 6.4 | [hidegeneralforumtopic](https://core.telegram.org/bots/api/methods/hidegeneralforumtopic.md) |
| method | `unhideGeneralForumTopic` | 6.4 | [unhidegeneralforumtopic](https://core.telegram.org/bots/api/methods/unhidegeneralforumtopic.md) |
| method | `unpinAllGeneralForumTopicMessages` | 6.8 | [unpinallgeneralforumtopicmessages](https://core.telegram.org/bots/api/methods/unpinallgeneralforumtopicmessages.md) |
| method | `answerCallbackQuery` | 2.0 | [answercallbackquery](https://core.telegram.org/bots/api/methods/answercallbackquery.md) |
| method | `answerWidgetQuery` | 10.4 | [answerwidgetquery](https://core.telegram.org/bots/api/methods/answerwidgetquery.md) |
| method | `answerGuestQuery` | 10.0 | [answerguestquery](https://core.telegram.org/bots/api/methods/answerguestquery.md) |
| method | `getUserChatBoosts` | 7.0 | [getuserchatboosts](https://core.telegram.org/bots/api/methods/getuserchatboosts.md) |
| method | `getBusinessConnection` | 7.2 | [getbusinessconnection](https://core.telegram.org/bots/api/methods/getbusinessconnection.md) |
| method | `getManagedBotToken` | 9.6 | [getmanagedbottoken](https://core.telegram.org/bots/api/methods/getmanagedbottoken.md) |
| method | `replaceManagedBotToken` | 9.6 | [replacemanagedbottoken](https://core.telegram.org/bots/api/methods/replacemanagedbottoken.md) |
| method | `getManagedBotAccessSettings` | 10.0 | [getmanagedbotaccesssettings](https://core.telegram.org/bots/api/methods/getmanagedbotaccesssettings.md) |
| method | `setManagedBotAccessSettings` | 10.0 | [setmanagedbotaccesssettings](https://core.telegram.org/bots/api/methods/setmanagedbotaccesssettings.md) |
| method | `setMySettings` | 10.5 | [setmysettings](https://core.telegram.org/bots/api/methods/setmysettings.md) |
| method | `setMyCommands` | 4.7 | [setmycommands](https://core.telegram.org/bots/api/methods/setmycommands.md) |
| method | `deleteMyCommands` | 5.3 | [deletemycommands](https://core.telegram.org/bots/api/methods/deletemycommands.md) |
| method | `getMyCommands` | 4.7 | [getmycommands](https://core.telegram.org/bots/api/methods/getmycommands.md) |
| method | `setMyName` | unresolved from changelog | [setmyname](https://core.telegram.org/bots/api/methods/setmyname.md) |
| method | `getMyName` | unresolved from changelog | [getmyname](https://core.telegram.org/bots/api/methods/getmyname.md) |
| method | `setMyDescription` | unresolved from changelog | [setmydescription](https://core.telegram.org/bots/api/methods/setmydescription.md) |
| method | `getMyDescription` | unresolved from changelog | [getmydescription](https://core.telegram.org/bots/api/methods/getmydescription.md) |
| method | `setMyShortDescription` | unresolved from changelog | [setmyshortdescription](https://core.telegram.org/bots/api/methods/setmyshortdescription.md) |
| method | `getMyShortDescription` | unresolved from changelog | [getmyshortdescription](https://core.telegram.org/bots/api/methods/getmyshortdescription.md) |
| method | `setMyProfilePhoto` | 9.4 | [setmyprofilephoto](https://core.telegram.org/bots/api/methods/setmyprofilephoto.md) |
| method | `removeMyProfilePhoto` | 9.4 | [removemyprofilephoto](https://core.telegram.org/bots/api/methods/removemyprofilephoto.md) |
| method | `setChatMenuButton` | 6.0 | [setchatmenubutton](https://core.telegram.org/bots/api/methods/setchatmenubutton.md) |
| method | `getChatMenuButton` | 6.0 | [getchatmenubutton](https://core.telegram.org/bots/api/methods/getchatmenubutton.md) |
| method | `setMyDefaultAdministratorRights` | 6.0 | [setmydefaultadministratorrights](https://core.telegram.org/bots/api/methods/setmydefaultadministratorrights.md) |
| method | `getMyDefaultAdministratorRights` | 6.0 | [getmydefaultadministratorrights](https://core.telegram.org/bots/api/methods/getmydefaultadministratorrights.md) |
| method | `getAvailableGifts` | 8.0 | [getavailablegifts](https://core.telegram.org/bots/api/methods/getavailablegifts.md) |
| method | `sendGift` | 8.0 | [sendgift](https://core.telegram.org/bots/api/methods/sendgift.md) |
| method | `giftPremiumSubscription` | 9.0 | [giftpremiumsubscription](https://core.telegram.org/bots/api/methods/giftpremiumsubscription.md) |
| method | `verifyUser` | 8.2 | [verifyuser](https://core.telegram.org/bots/api/methods/verifyuser.md) |
| method | `verifyChat` | 8.2 | [verifychat](https://core.telegram.org/bots/api/methods/verifychat.md) |
| method | `removeUserVerification` | 8.2 | [removeuserverification](https://core.telegram.org/bots/api/methods/removeuserverification.md) |
| method | `removeChatVerification` | 8.2 | [removechatverification](https://core.telegram.org/bots/api/methods/removechatverification.md) |
| method | `readBusinessMessage` | 9.0 | [readbusinessmessage](https://core.telegram.org/bots/api/methods/readbusinessmessage.md) |
| method | `deleteBusinessMessages` | 9.0 | [deletebusinessmessages](https://core.telegram.org/bots/api/methods/deletebusinessmessages.md) |
| method | `setBusinessAccountName` | 9.0 | [setbusinessaccountname](https://core.telegram.org/bots/api/methods/setbusinessaccountname.md) |
| method | `setBusinessAccountUsername` | 9.0 | [setbusinessaccountusername](https://core.telegram.org/bots/api/methods/setbusinessaccountusername.md) |
| method | `setBusinessAccountBio` | 9.0 | [setbusinessaccountbio](https://core.telegram.org/bots/api/methods/setbusinessaccountbio.md) |
| method | `setBusinessAccountProfilePhoto` | 9.0 | [setbusinessaccountprofilephoto](https://core.telegram.org/bots/api/methods/setbusinessaccountprofilephoto.md) |
| method | `removeBusinessAccountProfilePhoto` | 9.0 | [removebusinessaccountprofilephoto](https://core.telegram.org/bots/api/methods/removebusinessaccountprofilephoto.md) |
| method | `setBusinessAccountGiftSettings` | 9.0 | [setbusinessaccountgiftsettings](https://core.telegram.org/bots/api/methods/setbusinessaccountgiftsettings.md) |
| method | `getBusinessAccountStarBalance` | 9.0 | [getbusinessaccountstarbalance](https://core.telegram.org/bots/api/methods/getbusinessaccountstarbalance.md) |
| method | `transferBusinessAccountStars` | 9.0 | [transferbusinessaccountstars](https://core.telegram.org/bots/api/methods/transferbusinessaccountstars.md) |
| method | `getBusinessAccountGifts` | 9.0 | [getbusinessaccountgifts](https://core.telegram.org/bots/api/methods/getbusinessaccountgifts.md) |
| method | `getUserGifts` | 9.3 | [getusergifts](https://core.telegram.org/bots/api/methods/getusergifts.md) |
| method | `getChatGifts` | 9.3 | [getchatgifts](https://core.telegram.org/bots/api/methods/getchatgifts.md) |
| method | `getUniqueGift` | 10.4 | [getuniquegift](https://core.telegram.org/bots/api/methods/getuniquegift.md) |
| method | `convertGiftToStars` | 9.0 | [convertgifttostars](https://core.telegram.org/bots/api/methods/convertgifttostars.md) |
| method | `upgradeGift` | 9.0 | [upgradegift](https://core.telegram.org/bots/api/methods/upgradegift.md) |
| method | `transferGift` | 9.0 | [transfergift](https://core.telegram.org/bots/api/methods/transfergift.md) |
| method | `deleteBusinessAccountGift` | 10.4 | [deletebusinessaccountgift](https://core.telegram.org/bots/api/methods/deletebusinessaccountgift.md) |
| method | `postStory` | 9.0 | [poststory](https://core.telegram.org/bots/api/methods/poststory.md) |
| method | `repostStory` | 9.3 | [repoststory](https://core.telegram.org/bots/api/methods/repoststory.md) |
| method | `editStory` | 9.0 | [editstory](https://core.telegram.org/bots/api/methods/editstory.md) |
| method | `deleteStory` | 9.0 | [deletestory](https://core.telegram.org/bots/api/methods/deletestory.md) |
| method | `answerWebAppQuery` | 6.0 | [answerwebappquery](https://core.telegram.org/bots/api/methods/answerwebappquery.md) |
| method | `savePreparedInlineMessage` | 8.0 | [savepreparedinlinemessage](https://core.telegram.org/bots/api/methods/savepreparedinlinemessage.md) |
| method | `savePreparedKeyboardButton` | 9.6 | [savepreparedkeyboardbutton](https://core.telegram.org/bots/api/methods/savepreparedkeyboardbutton.md) |
| method | `editMessageText` | 2.0 | [editmessagetext](https://core.telegram.org/bots/api/methods/editmessagetext.md) |
| method | `editMessageCaption` | 2.0 | [editmessagecaption](https://core.telegram.org/bots/api/methods/editmessagecaption.md) |
| method | `editMessageMedia` | 4.0 | [editmessagemedia](https://core.telegram.org/bots/api/methods/editmessagemedia.md) |
| method | `editMessageLiveLocation` | unresolved from changelog | [editmessagelivelocation](https://core.telegram.org/bots/api/methods/editmessagelivelocation.md) |
| method | `stopMessageLiveLocation` | unresolved from changelog | [stopmessagelivelocation](https://core.telegram.org/bots/api/methods/stopmessagelivelocation.md) |
| method | `editMessageChecklist` | 9.1 | [editmessagechecklist](https://core.telegram.org/bots/api/methods/editmessagechecklist.md) |
| method | `editMessageWidgetData` | 10.4 | [editmessagewidgetdata](https://core.telegram.org/bots/api/methods/editmessagewidgetdata.md) |
| method | `editSharedWidgetData` | 10.4 | [editsharedwidgetdata](https://core.telegram.org/bots/api/methods/editsharedwidgetdata.md) |
| method | `editMessageReplyMarkup` | 2.0 | [editmessagereplymarkup](https://core.telegram.org/bots/api/methods/editmessagereplymarkup.md) |
| method | `stopPoll` | 4.2 | [stoppoll](https://core.telegram.org/bots/api/methods/stoppoll.md) |
| method | `editEphemeralMessageText` | 10.2 | [editephemeralmessagetext](https://core.telegram.org/bots/api/methods/editephemeralmessagetext.md) |
| method | `editEphemeralMessageMedia` | 10.2 | [editephemeralmessagemedia](https://core.telegram.org/bots/api/methods/editephemeralmessagemedia.md) |
| method | `editEphemeralMessageCaption` | 10.2 | [editephemeralmessagecaption](https://core.telegram.org/bots/api/methods/editephemeralmessagecaption.md) |
| method | `editEphemeralMessageReplyMarkup` | 10.2 | [editephemeralmessagereplymarkup](https://core.telegram.org/bots/api/methods/editephemeralmessagereplymarkup.md) |
| method | `approveSuggestedPost` | 9.2 | [approvesuggestedpost](https://core.telegram.org/bots/api/methods/approvesuggestedpost.md) |
| method | `declineSuggestedPost` | 9.2 | [declinesuggestedpost](https://core.telegram.org/bots/api/methods/declinesuggestedpost.md) |
| method | `deleteMessage` | unresolved from changelog | [deletemessage](https://core.telegram.org/bots/api/methods/deletemessage.md) |
| method | `deleteMessages` | 7.0 | [deletemessages](https://core.telegram.org/bots/api/methods/deletemessages.md) |
| method | `deleteEphemeralMessage` | 10.2 | [deleteephemeralmessage](https://core.telegram.org/bots/api/methods/deleteephemeralmessage.md) |
| method | `deleteMessageReaction` | 10.0 | [deletemessagereaction](https://core.telegram.org/bots/api/methods/deletemessagereaction.md) |
| method | `deleteAllMessageReactions` | 10.0 | [deleteallmessagereactions](https://core.telegram.org/bots/api/methods/deleteallmessagereactions.md) |
| method | `sendSticker` | unresolved from changelog | [sendsticker](https://core.telegram.org/bots/api/methods/sendsticker.md) |
| method | `getStickerSet` | 3.2 | [getstickerset](https://core.telegram.org/bots/api/methods/getstickerset.md) |
| method | `getCustomEmojiStickers` | 6.2 | [getcustomemojistickers](https://core.telegram.org/bots/api/methods/getcustomemojistickers.md) |
| method | `uploadStickerFile` | 3.2 | [uploadstickerfile](https://core.telegram.org/bots/api/methods/uploadstickerfile.md) |
| method | `createNewStickerSet` | 3.2 | [createnewstickerset](https://core.telegram.org/bots/api/methods/createnewstickerset.md) |
| method | `addStickerToSet` | 3.2 | [addstickertoset](https://core.telegram.org/bots/api/methods/addstickertoset.md) |
| method | `setStickerPositionInSet` | 3.2 | [setstickerpositioninset](https://core.telegram.org/bots/api/methods/setstickerpositioninset.md) |
| method | `deleteStickerFromSet` | 3.2 | [deletestickerfromset](https://core.telegram.org/bots/api/methods/deletestickerfromset.md) |
| method | `replaceStickerInSet` | 7.2 | [replacestickerinset](https://core.telegram.org/bots/api/methods/replacestickerinset.md) |
| method | `setStickerEmojiList` | 6.6 | [setstickeremojilist](https://core.telegram.org/bots/api/methods/setstickeremojilist.md) |
| method | `setStickerKeywords` | 6.6 | [setstickerkeywords](https://core.telegram.org/bots/api/methods/setstickerkeywords.md) |
| method | `setStickerMaskPosition` | 6.6 | [setstickermaskposition](https://core.telegram.org/bots/api/methods/setstickermaskposition.md) |
| method | `setStickerSetTitle` | 6.6 | [setstickersettitle](https://core.telegram.org/bots/api/methods/setstickersettitle.md) |
| method | `setStickerSetThumbnail` | 6.6 | [setstickersetthumbnail](https://core.telegram.org/bots/api/methods/setstickersetthumbnail.md) |
| method | `setCustomEmojiStickerSetThumbnail` | 6.6 | [setcustomemojistickersetthumbnail](https://core.telegram.org/bots/api/methods/setcustomemojistickersetthumbnail.md) |
| method | `deleteStickerSet` | 6.6 | [deletestickerset](https://core.telegram.org/bots/api/methods/deletestickerset.md) |
| method | `answerInlineQuery` | unresolved from changelog | [answerinlinequery](https://core.telegram.org/bots/api/methods/answerinlinequery.md) |
| method | `sendInvoice` | 3.0 | [sendinvoice](https://core.telegram.org/bots/api/methods/sendinvoice.md) |
| method | `createInvoiceLink` | 6.1 | [createinvoicelink](https://core.telegram.org/bots/api/methods/createinvoicelink.md) |
| method | `answerShippingQuery` | 3.0 | [answershippingquery](https://core.telegram.org/bots/api/methods/answershippingquery.md) |
| method | `answerPreCheckoutQuery` | 3.0 | [answerprecheckoutquery](https://core.telegram.org/bots/api/methods/answerprecheckoutquery.md) |
| method | `getMyStarBalance` | 9.1 | [getmystarbalance](https://core.telegram.org/bots/api/methods/getmystarbalance.md) |
| method | `getStarTransactions` | 7.5 | [getstartransactions](https://core.telegram.org/bots/api/methods/getstartransactions.md) |
| method | `refundStarPayment` | 7.4 | [refundstarpayment](https://core.telegram.org/bots/api/methods/refundstarpayment.md) |
| method | `editUserStarSubscription` | 8.0 | [edituserstarsubscription](https://core.telegram.org/bots/api/methods/edituserstarsubscription.md) |
| method | `setPassportDataErrors` | unresolved from changelog | [setpassportdataerrors](https://core.telegram.org/bots/api/methods/setpassportdataerrors.md) |
| method | `sendGame` | 2.2 | [sendgame](https://core.telegram.org/bots/api/methods/sendgame.md) |
| method | `setGameScore` | 2.2 | [setgamescore](https://core.telegram.org/bots/api/methods/setgamescore.md) |
| method | `getGameHighScores` | 2.2 | [getgamehighscores](https://core.telegram.org/bots/api/methods/getgamehighscores.md) |
| method | `sendRichMessageDraft` | 10.1 | [sendrichmessagedraft](https://core.telegram.org/bots/api/methods/sendrichmessagedraft.md) |
| method | `sendRichMessage` | 10.1 | [sendrichmessage](https://core.telegram.org/bots/api/methods/sendrichmessage.md) |
| type | `ResponseParameters` | unresolved from changelog | [responseparameters](https://core.telegram.org/bots/api/types/responseparameters.md) |
| type | `Update` | unresolved from changelog | [update](https://core.telegram.org/bots/api/types/update.md) |
| type | `Video` | unresolved from changelog | [video](https://core.telegram.org/bots/api/types/video.md) |
| type | `PhotoSize` | unresolved from changelog | [photosize](https://core.telegram.org/bots/api/types/photosize.md) |
| type | `BotCommand` | unresolved from changelog | [botcommand](https://core.telegram.org/bots/api/types/botcommand.md) |
| type | `Game` | unresolved from changelog | [game](https://core.telegram.org/bots/api/types/game.md) |
| type | `InlineQueryResultGame` | 2.2 | [inlinequeryresultgame](https://core.telegram.org/bots/api/types/inlinequeryresultgame.md) |
| type | `CallbackQuery` | 2.0 | [callbackquery](https://core.telegram.org/bots/api/types/callbackquery.md) |
| type | `InlineKeyboardButton` | 2.0 | [inlinekeyboardbutton](https://core.telegram.org/bots/api/types/inlinekeyboardbutton.md) |
| type | `WebhookInfo` | unresolved from changelog | [webhookinfo](https://core.telegram.org/bots/api/types/webhookinfo.md) |
| type | `BotFullInfo` | 10.5 | [botfullinfo](https://core.telegram.org/bots/api/types/botfullinfo.md) |
| type | `User` | unresolved from changelog | [user](https://core.telegram.org/bots/api/types/user.md) |
| type | `Chat` | unresolved from changelog | [chat](https://core.telegram.org/bots/api/types/chat.md) |
| type | `ChatFullInfo` | 7.3 | [chatfullinfo](https://core.telegram.org/bots/api/types/chatfullinfo.md) |
| type | `Message` | unresolved from changelog | [message](https://core.telegram.org/bots/api/types/message.md) |
| type | `MessageId` | unresolved from changelog | [messageid](https://core.telegram.org/bots/api/types/messageid.md) |
| type | `InaccessibleMessage` | unresolved from changelog | [inaccessiblemessage](https://core.telegram.org/bots/api/types/inaccessiblemessage.md) |
| type | `MaybeInaccessibleMessage` | unresolved from changelog | [maybeinaccessiblemessage](https://core.telegram.org/bots/api/types/maybeinaccessiblemessage.md) |
| type | `MessageEntity` | 2.0 | [messageentity](https://core.telegram.org/bots/api/types/messageentity.md) |
| type | `TextQuote` | 7.0 | [textquote](https://core.telegram.org/bots/api/types/textquote.md) |
| type | `ExternalReplyInfo` | 7.0 | [externalreplyinfo](https://core.telegram.org/bots/api/types/externalreplyinfo.md) |
| type | `ReplyParameters` | 7.0 | [replyparameters](https://core.telegram.org/bots/api/types/replyparameters.md) |
| type | `EphemeralMessageParameters` | 10.3 | [ephemeralmessageparameters](https://core.telegram.org/bots/api/types/ephemeralmessageparameters.md) |
| type | `MessageOrigin` | 7.0 | [messageorigin](https://core.telegram.org/bots/api/types/messageorigin.md) |
| type | `MessageOriginUser` | unresolved from changelog | [messageoriginuser](https://core.telegram.org/bots/api/types/messageoriginuser.md) |
| type | `MessageOriginHiddenUser` | unresolved from changelog | [messageoriginhiddenuser](https://core.telegram.org/bots/api/types/messageoriginhiddenuser.md) |
| type | `MessageOriginChat` | unresolved from changelog | [messageoriginchat](https://core.telegram.org/bots/api/types/messageoriginchat.md) |
| type | `MessageOriginChannel` | unresolved from changelog | [messageoriginchannel](https://core.telegram.org/bots/api/types/messageoriginchannel.md) |
| type | `Animation` | unresolved from changelog | [animation](https://core.telegram.org/bots/api/types/animation.md) |
| type | `Audio` | unresolved from changelog | [audio](https://core.telegram.org/bots/api/types/audio.md) |
| type | `Document` | unresolved from changelog | [document](https://core.telegram.org/bots/api/types/document.md) |
| type | `LivePhoto` | 10.0 | [livephoto](https://core.telegram.org/bots/api/types/livephoto.md) |
| type | `Story` | unresolved from changelog | [story](https://core.telegram.org/bots/api/types/story.md) |
| type | `VideoQuality` | 9.4 | [videoquality](https://core.telegram.org/bots/api/types/videoquality.md) |
| type | `VideoNote` | unresolved from changelog | [videonote](https://core.telegram.org/bots/api/types/videonote.md) |
| type | `Voice` | unresolved from changelog | [voice](https://core.telegram.org/bots/api/types/voice.md) |
| type | `Widget` | 10.4 | [widget](https://core.telegram.org/bots/api/types/widget.md) |
| type | `PaidMediaInfo` | 7.6 | [paidmediainfo](https://core.telegram.org/bots/api/types/paidmediainfo.md) |
| type | `PaidMedia` | 7.6 | [paidmedia](https://core.telegram.org/bots/api/types/paidmedia.md) |
| type | `PaidMediaLivePhoto` | 10.0 | [paidmedialivephoto](https://core.telegram.org/bots/api/types/paidmedialivephoto.md) |
| type | `PaidMediaPhoto` | 7.6 | [paidmediaphoto](https://core.telegram.org/bots/api/types/paidmediaphoto.md) |
| type | `PaidMediaPreview` | 7.6 | [paidmediapreview](https://core.telegram.org/bots/api/types/paidmediapreview.md) |
| type | `PaidMediaVideo` | 7.6 | [paidmediavideo](https://core.telegram.org/bots/api/types/paidmediavideo.md) |
| type | `Contact` | unresolved from changelog | [contact](https://core.telegram.org/bots/api/types/contact.md) |
| type | `Dice` | unresolved from changelog | [dice](https://core.telegram.org/bots/api/types/dice.md) |
| type | `Link` | 10.1 | [link](https://core.telegram.org/bots/api/types/link.md) |
| type | `PollMedia` | 10.0 | [pollmedia](https://core.telegram.org/bots/api/types/pollmedia.md) |
| type | `InputPollMedia` | 10.0 | [inputpollmedia](https://core.telegram.org/bots/api/types/inputpollmedia.md) |
| type | `InputPollOptionMedia` | 10.0 | [inputpolloptionmedia](https://core.telegram.org/bots/api/types/inputpolloptionmedia.md) |
| type | `PollOption` | unresolved from changelog | [polloption](https://core.telegram.org/bots/api/types/polloption.md) |
| type | `InputPollOption` | 7.3 | [inputpolloption](https://core.telegram.org/bots/api/types/inputpolloption.md) |
| type | `PollAnswer` | 4.6 | [pollanswer](https://core.telegram.org/bots/api/types/pollanswer.md) |
| type | `Poll` | 4.2 | [poll](https://core.telegram.org/bots/api/types/poll.md) |
| type | `ChecklistTask` | 9.1 | [checklisttask](https://core.telegram.org/bots/api/types/checklisttask.md) |
| type | `Checklist` | 9.1 | [checklist](https://core.telegram.org/bots/api/types/checklist.md) |
| type | `InputChecklistTask` | 9.1 | [inputchecklisttask](https://core.telegram.org/bots/api/types/inputchecklisttask.md) |
| type | `InputChecklist` | 9.1 | [inputchecklist](https://core.telegram.org/bots/api/types/inputchecklist.md) |
| type | `Location` | unresolved from changelog | [location](https://core.telegram.org/bots/api/types/location.md) |
| type | `Venue` | 2.0 | [venue](https://core.telegram.org/bots/api/types/venue.md) |
| type | `WebAppData` | 6.0 | [webappdata](https://core.telegram.org/bots/api/types/webappdata.md) |
| type | `ProximityAlertTriggered` | 5.0 | [proximityalerttriggered](https://core.telegram.org/bots/api/types/proximityalerttriggered.md) |
| type | `MessageAutoDeleteTimerChanged` | 5.1 | [messageautodeletetimerchanged](https://core.telegram.org/bots/api/types/messageautodeletetimerchanged.md) |
| type | `ManagedBotCreated` | 9.6 | [managedbotcreated](https://core.telegram.org/bots/api/types/managedbotcreated.md) |
| type | `ManagedBotUpdated` | 9.6 | [managedbotupdated](https://core.telegram.org/bots/api/types/managedbotupdated.md) |
| type | `BotSubscriptionUpdated` | 10.2 | [botsubscriptionupdated](https://core.telegram.org/bots/api/types/botsubscriptionupdated.md) |
| type | `MessageGenerationStopped` | 10.3 | [messagegenerationstopped](https://core.telegram.org/bots/api/types/messagegenerationstopped.md) |
| type | `PollOptionAdded` | 9.6 | [polloptionadded](https://core.telegram.org/bots/api/types/polloptionadded.md) |
| type | `PollOptionDeleted` | 9.6 | [polloptiondeleted](https://core.telegram.org/bots/api/types/polloptiondeleted.md) |
| type | `ChatBoostAdded` | 7.1 | [chatboostadded](https://core.telegram.org/bots/api/types/chatboostadded.md) |
| type | `BackgroundFill` | 7.3 | [backgroundfill](https://core.telegram.org/bots/api/types/backgroundfill.md) |
| type | `BackgroundFillSolid` | unresolved from changelog | [backgroundfillsolid](https://core.telegram.org/bots/api/types/backgroundfillsolid.md) |
| type | `BackgroundFillGradient` | unresolved from changelog | [backgroundfillgradient](https://core.telegram.org/bots/api/types/backgroundfillgradient.md) |
| type | `BackgroundFillFreeformGradient` | unresolved from changelog | [backgroundfillfreeformgradient](https://core.telegram.org/bots/api/types/backgroundfillfreeformgradient.md) |
| type | `BackgroundType` | 7.3 | [backgroundtype](https://core.telegram.org/bots/api/types/backgroundtype.md) |
| type | `BackgroundTypeFill` | unresolved from changelog | [backgroundtypefill](https://core.telegram.org/bots/api/types/backgroundtypefill.md) |
| type | `BackgroundTypeWallpaper` | unresolved from changelog | [backgroundtypewallpaper](https://core.telegram.org/bots/api/types/backgroundtypewallpaper.md) |
| type | `BackgroundTypePattern` | unresolved from changelog | [backgroundtypepattern](https://core.telegram.org/bots/api/types/backgroundtypepattern.md) |
| type | `BackgroundTypeChatTheme` | unresolved from changelog | [backgroundtypechattheme](https://core.telegram.org/bots/api/types/backgroundtypechattheme.md) |
| type | `ChatBackground` | 7.3 | [chatbackground](https://core.telegram.org/bots/api/types/chatbackground.md) |
| type | `ChecklistTasksDone` | 9.1 | [checklisttasksdone](https://core.telegram.org/bots/api/types/checklisttasksdone.md) |
| type | `ChecklistTasksAdded` | 9.1 | [checklisttasksadded](https://core.telegram.org/bots/api/types/checklisttasksadded.md) |
| type | `CommunityChatAdded` | 10.2 | [communitychatadded](https://core.telegram.org/bots/api/types/communitychatadded.md) |
| type | `CommunityChatJoined` | 10.3 | [communitychatjoined](https://core.telegram.org/bots/api/types/communitychatjoined.md) |
| type | `CommunityChatRemoved` | 10.2 | [communitychatremoved](https://core.telegram.org/bots/api/types/communitychatremoved.md) |
| type | `ForumTopicCreated` | 6.3 | [forumtopiccreated](https://core.telegram.org/bots/api/types/forumtopiccreated.md) |
| type | `ForumTopicClosed` | 6.3 | [forumtopicclosed](https://core.telegram.org/bots/api/types/forumtopicclosed.md) |
| type | `ForumTopicEdited` | 6.4 | [forumtopicedited](https://core.telegram.org/bots/api/types/forumtopicedited.md) |
| type | `ForumTopicReopened` | 6.3 | [forumtopicreopened](https://core.telegram.org/bots/api/types/forumtopicreopened.md) |
| type | `GeneralForumTopicHidden` | 6.4 | [generalforumtopichidden](https://core.telegram.org/bots/api/types/generalforumtopichidden.md) |
| type | `GeneralForumTopicUnhidden` | 6.4 | [generalforumtopicunhidden](https://core.telegram.org/bots/api/types/generalforumtopicunhidden.md) |
| type | `SharedUser` | unresolved from changelog | [shareduser](https://core.telegram.org/bots/api/types/shareduser.md) |
| type | `UsersShared` | 7.0 | [usersshared](https://core.telegram.org/bots/api/types/usersshared.md) |
| type | `ChatShared` | 6.5 | [chatshared](https://core.telegram.org/bots/api/types/chatshared.md) |
| type | `WriteAccessAllowed` | 6.4 | [writeaccessallowed](https://core.telegram.org/bots/api/types/writeaccessallowed.md) |
| type | `VideoChatScheduled` | unresolved from changelog | [videochatscheduled](https://core.telegram.org/bots/api/types/videochatscheduled.md) |
| type | `VideoChatStarted` | unresolved from changelog | [videochatstarted](https://core.telegram.org/bots/api/types/videochatstarted.md) |
| type | `VideoChatEnded` | unresolved from changelog | [videochatended](https://core.telegram.org/bots/api/types/videochatended.md) |
| type | `VideoChatParticipantsInvited` | unresolved from changelog | [videochatparticipantsinvited](https://core.telegram.org/bots/api/types/videochatparticipantsinvited.md) |
| type | `PaidMessagePriceChanged` | 9.0 | [paidmessagepricechanged](https://core.telegram.org/bots/api/types/paidmessagepricechanged.md) |
| type | `DirectMessagePriceChanged` | 9.1 | [directmessagepricechanged](https://core.telegram.org/bots/api/types/directmessagepricechanged.md) |
| type | `SuggestedPostApproved` | 9.2 | [suggestedpostapproved](https://core.telegram.org/bots/api/types/suggestedpostapproved.md) |
| type | `SuggestedPostApprovalFailed` | 9.2 | [suggestedpostapprovalfailed](https://core.telegram.org/bots/api/types/suggestedpostapprovalfailed.md) |
| type | `SuggestedPostDeclined` | 9.2 | [suggestedpostdeclined](https://core.telegram.org/bots/api/types/suggestedpostdeclined.md) |
| type | `SuggestedPostPaid` | 9.2 | [suggestedpostpaid](https://core.telegram.org/bots/api/types/suggestedpostpaid.md) |
| type | `SuggestedPostRefunded` | 9.2 | [suggestedpostrefunded](https://core.telegram.org/bots/api/types/suggestedpostrefunded.md) |
| type | `PaidMessagesWaived` | 10.4 | [paidmessageswaived](https://core.telegram.org/bots/api/types/paidmessageswaived.md) |
| type | `TonWalletTransfer` | 10.4 | [tonwallettransfer](https://core.telegram.org/bots/api/types/tonwallettransfer.md) |
| type | `GiveawayCreated` | 7.0 | [giveawaycreated](https://core.telegram.org/bots/api/types/giveawaycreated.md) |
| type | `Giveaway` | 7.0 | [giveaway](https://core.telegram.org/bots/api/types/giveaway.md) |
| type | `GiveawayWinners` | 7.0 | [giveawaywinners](https://core.telegram.org/bots/api/types/giveawaywinners.md) |
| type | `GiveawayCompleted` | 7.0 | [giveawaycompleted](https://core.telegram.org/bots/api/types/giveawaycompleted.md) |
| type | `LinkPreviewOptions` | 7.0 | [linkpreviewoptions](https://core.telegram.org/bots/api/types/linkpreviewoptions.md) |
| type | `SuggestedPostPrice` | 9.2 | [suggestedpostprice](https://core.telegram.org/bots/api/types/suggestedpostprice.md) |
| type | `SuggestedPostInfo` | 9.2 | [suggestedpostinfo](https://core.telegram.org/bots/api/types/suggestedpostinfo.md) |
| type | `SuggestedPostParameters` | 9.2 | [suggestedpostparameters](https://core.telegram.org/bots/api/types/suggestedpostparameters.md) |
| type | `DirectMessagesTopic` | 9.2 | [directmessagestopic](https://core.telegram.org/bots/api/types/directmessagestopic.md) |
| type | `UserProfilePhotos` | unresolved from changelog | [userprofilephotos](https://core.telegram.org/bots/api/types/userprofilephotos.md) |
| type | `UserProfileAudios` | 9.4 | [userprofileaudios](https://core.telegram.org/bots/api/types/userprofileaudios.md) |
| type | `File` | unresolved from changelog | [file](https://core.telegram.org/bots/api/types/file.md) |
| type | `WebAppInfo` | 6.0 | [webappinfo](https://core.telegram.org/bots/api/types/webappinfo.md) |
| type | `ReplyKeyboardMarkup` | unresolved from changelog | [replykeyboardmarkup](https://core.telegram.org/bots/api/types/replykeyboardmarkup.md) |
| type | `KeyboardButton` | unresolved from changelog | [keyboardbutton](https://core.telegram.org/bots/api/types/keyboardbutton.md) |
| type | `KeyboardButtonRequestUsers` | 7.0 | [keyboardbuttonrequestusers](https://core.telegram.org/bots/api/types/keyboardbuttonrequestusers.md) |
| type | `KeyboardButtonRequestChat` | 6.5 | [keyboardbuttonrequestchat](https://core.telegram.org/bots/api/types/keyboardbuttonrequestchat.md) |
| type | `KeyboardButtonRequestManagedBot` | 9.6 | [keyboardbuttonrequestmanagedbot](https://core.telegram.org/bots/api/types/keyboardbuttonrequestmanagedbot.md) |
| type | `KeyboardButtonPollType` | 4.6 | [keyboardbuttonpolltype](https://core.telegram.org/bots/api/types/keyboardbuttonpolltype.md) |
| type | `ReplyKeyboardRemove` | unresolved from changelog | [replykeyboardremove](https://core.telegram.org/bots/api/types/replykeyboardremove.md) |
| type | `InlineKeyboardMarkup` | 2.0 | [inlinekeyboardmarkup](https://core.telegram.org/bots/api/types/inlinekeyboardmarkup.md) |
| type | `LoginUrl` | 4.3 | [loginurl](https://core.telegram.org/bots/api/types/loginurl.md) |
| type | `SwitchInlineQueryChosenChat` | unresolved from changelog | [switchinlinequerychosenchat](https://core.telegram.org/bots/api/types/switchinlinequerychosenchat.md) |
| type | `CopyTextButton` | 7.11 | [copytextbutton](https://core.telegram.org/bots/api/types/copytextbutton.md) |
| type | `DisabledButton` | 10.3 | [disabledbutton](https://core.telegram.org/bots/api/types/disabledbutton.md) |
| type | `WidgetQueryType` | 10.4 | [widgetquerytype](https://core.telegram.org/bots/api/types/widgetquerytype.md) |
| type | `WidgetQueryTypeData` | 10.4 | [widgetquerytypedata](https://core.telegram.org/bots/api/types/widgetquerytypedata.md) |
| type | `WidgetQueryTypeSignData` | 10.4 | [widgetquerytypesigndata](https://core.telegram.org/bots/api/types/widgetquerytypesigndata.md) |
| type | `WidgetQueryTypeSentTransaction` | 10.4 | [widgetquerytypesenttransaction](https://core.telegram.org/bots/api/types/widgetquerytypesenttransaction.md) |
| type | `WidgetQueryWallet` | 10.4 | [widgetquerywallet](https://core.telegram.org/bots/api/types/widgetquerywallet.md) |
| type | `WidgetQuery` | 10.4 | [widgetquery](https://core.telegram.org/bots/api/types/widgetquery.md) |
| type | `SharedWidgetQuery` | 10.4 | [sharedwidgetquery](https://core.telegram.org/bots/api/types/sharedwidgetquery.md) |
| type | `ForceReply` | unresolved from changelog | [forcereply](https://core.telegram.org/bots/api/types/forcereply.md) |
| type | `Community` | 10.2 | [community](https://core.telegram.org/bots/api/types/community.md) |
| type | `ChatPhoto` | unresolved from changelog | [chatphoto](https://core.telegram.org/bots/api/types/chatphoto.md) |
| type | `ChatInviteLink` | 5.1 | [chatinvitelink](https://core.telegram.org/bots/api/types/chatinvitelink.md) |
| type | `ChatAdministratorRights` | 6.0 | [chatadministratorrights](https://core.telegram.org/bots/api/types/chatadministratorrights.md) |
| type | `ChatMemberUpdated` | 5.1 | [chatmemberupdated](https://core.telegram.org/bots/api/types/chatmemberupdated.md) |
| type | `ChatMember` | unresolved from changelog | [chatmember](https://core.telegram.org/bots/api/types/chatmember.md) |
| type | `ChatMemberOwner` | unresolved from changelog | [chatmemberowner](https://core.telegram.org/bots/api/types/chatmemberowner.md) |
| type | `ChatMemberAdministrator` | unresolved from changelog | [chatmemberadministrator](https://core.telegram.org/bots/api/types/chatmemberadministrator.md) |
| type | `ChatMemberMember` | unresolved from changelog | [chatmembermember](https://core.telegram.org/bots/api/types/chatmembermember.md) |
| type | `ChatMemberRestricted` | unresolved from changelog | [chatmemberrestricted](https://core.telegram.org/bots/api/types/chatmemberrestricted.md) |
| type | `ChatMemberLeft` | unresolved from changelog | [chatmemberleft](https://core.telegram.org/bots/api/types/chatmemberleft.md) |
| type | `ChatMemberBanned` | unresolved from changelog | [chatmemberbanned](https://core.telegram.org/bots/api/types/chatmemberbanned.md) |
| type | `ChatJoinRequest` | 5.4 | [chatjoinrequest](https://core.telegram.org/bots/api/types/chatjoinrequest.md) |
| type | `ChatPermissions` | 4.4 | [chatpermissions](https://core.telegram.org/bots/api/types/chatpermissions.md) |
| type | `Birthdate` | 7.2 | [birthdate](https://core.telegram.org/bots/api/types/birthdate.md) |
| type | `BusinessIntro` | 7.2 | [businessintro](https://core.telegram.org/bots/api/types/businessintro.md) |
| type | `BusinessLocation` | 7.2 | [businesslocation](https://core.telegram.org/bots/api/types/businesslocation.md) |
| type | `BusinessOpeningHoursInterval` | 7.2 | [businessopeninghoursinterval](https://core.telegram.org/bots/api/types/businessopeninghoursinterval.md) |
| type | `BusinessOpeningHours` | 7.2 | [businessopeninghours](https://core.telegram.org/bots/api/types/businessopeninghours.md) |
| type | `UserRating` | 9.3 | [userrating](https://core.telegram.org/bots/api/types/userrating.md) |
| type | `AreaPosition` | 10.4 | [areaposition](https://core.telegram.org/bots/api/types/areaposition.md) |
| type | `TonNft` | 10.4 | [tonnft](https://core.telegram.org/bots/api/types/tonnft.md) |
| type | `TonNftAttribute` | 10.4 | [tonnftattribute](https://core.telegram.org/bots/api/types/tonnftattribute.md) |
| type | `TonWalletCardSticker` | 10.4 | [tonwalletcardsticker](https://core.telegram.org/bots/api/types/tonwalletcardsticker.md) |
| type | `TonWalletCard` | 10.4 | [tonwalletcard](https://core.telegram.org/bots/api/types/tonwalletcard.md) |
| type | `EmojiType` | 10.4 | [emojitype](https://core.telegram.org/bots/api/types/emojitype.md) |
| type | `EmojiTypeEmoji` | 10.4 | [emojitypeemoji](https://core.telegram.org/bots/api/types/emojitypeemoji.md) |
| type | `EmojiTypeCustomEmoji` | 10.4 | [emojitypecustomemoji](https://core.telegram.org/bots/api/types/emojitypecustomemoji.md) |
| type | `ChatShareTheme` | 10.4 | [chatsharetheme](https://core.telegram.org/bots/api/types/chatsharetheme.md) |
| type | `ChatShareThemeEmoji` | 10.4 | [chatsharethemeemoji](https://core.telegram.org/bots/api/types/chatsharethemeemoji.md) |
| type | `ChatShareThemeUniqueGift` | 10.4 | [chatsharethemeuniquegift](https://core.telegram.org/bots/api/types/chatsharethemeuniquegift.md) |
| type | `ChatShareThemeBackdrops` | 10.4 | [chatsharethemebackdrops](https://core.telegram.org/bots/api/types/chatsharethemebackdrops.md) |
| type | `ChatShareThemeBackdrop` | 10.4 | [chatsharethemebackdrop](https://core.telegram.org/bots/api/types/chatsharethemebackdrop.md) |
| type | `LocationAddress` | 9.0 | [locationaddress](https://core.telegram.org/bots/api/types/locationaddress.md) |
| type | `StoryAreaType` | unresolved from changelog | [storyareatype](https://core.telegram.org/bots/api/types/storyareatype.md) |
| type | `StoryAreaTypeLocation` | 9.0 | [storyareatypelocation](https://core.telegram.org/bots/api/types/storyareatypelocation.md) |
| type | `StoryAreaTypeSuggestedReaction` | 9.0 | [storyareatypesuggestedreaction](https://core.telegram.org/bots/api/types/storyareatypesuggestedreaction.md) |
| type | `StoryAreaTypeLink` | 9.0 | [storyareatypelink](https://core.telegram.org/bots/api/types/storyareatypelink.md) |
| type | `StoryAreaTypeWeather` | 9.0 | [storyareatypeweather](https://core.telegram.org/bots/api/types/storyareatypeweather.md) |
| type | `StoryAreaTypeUniqueGift` | 9.0 | [storyareatypeuniquegift](https://core.telegram.org/bots/api/types/storyareatypeuniquegift.md) |
| type | `StoryArea` | 9.0 | [storyarea](https://core.telegram.org/bots/api/types/storyarea.md) |
| type | `ChatLocation` | 5.0 | [chatlocation](https://core.telegram.org/bots/api/types/chatlocation.md) |
| type | `ReactionType` | unresolved from changelog | [reactiontype](https://core.telegram.org/bots/api/types/reactiontype.md) |
| type | `ReactionTypeEmoji` | 7.0 | [reactiontypeemoji](https://core.telegram.org/bots/api/types/reactiontypeemoji.md) |
| type | `ReactionTypeCustomEmoji` | 7.0 | [reactiontypecustomemoji](https://core.telegram.org/bots/api/types/reactiontypecustomemoji.md) |
| type | `ReactionTypePaid` | unresolved from changelog | [reactiontypepaid](https://core.telegram.org/bots/api/types/reactiontypepaid.md) |
| type | `ReactionCount` | unresolved from changelog | [reactioncount](https://core.telegram.org/bots/api/types/reactioncount.md) |
| type | `MessageReactionUpdated` | 7.0 | [messagereactionupdated](https://core.telegram.org/bots/api/types/messagereactionupdated.md) |
| type | `MessageReactionCountUpdated` | 7.0 | [messagereactioncountupdated](https://core.telegram.org/bots/api/types/messagereactioncountupdated.md) |
| type | `ForumTopic` | unresolved from changelog | [forumtopic](https://core.telegram.org/bots/api/types/forumtopic.md) |
| type | `GiftBackground` | 9.3 | [giftbackground](https://core.telegram.org/bots/api/types/giftbackground.md) |
| type | `Gift` | 8.0 | [gift](https://core.telegram.org/bots/api/types/gift.md) |
| type | `Gifts` | 8.0 | [gifts](https://core.telegram.org/bots/api/types/gifts.md) |
| type | `UniqueGiftModel` | 9.0 | [uniquegiftmodel](https://core.telegram.org/bots/api/types/uniquegiftmodel.md) |
| type | `UniqueGiftSymbol` | 9.0 | [uniquegiftsymbol](https://core.telegram.org/bots/api/types/uniquegiftsymbol.md) |
| type | `UniqueGiftBackdropColors` | 9.0 | [uniquegiftbackdropcolors](https://core.telegram.org/bots/api/types/uniquegiftbackdropcolors.md) |
| type | `UniqueGiftBackdrop` | 9.0 | [uniquegiftbackdrop](https://core.telegram.org/bots/api/types/uniquegiftbackdrop.md) |
| type | `UniqueGiftColors` | 9.3 | [uniquegiftcolors](https://core.telegram.org/bots/api/types/uniquegiftcolors.md) |
| type | `UniqueGift` | 9.0 | [uniquegift](https://core.telegram.org/bots/api/types/uniquegift.md) |
| type | `GiftInfo` | 9.0 | [giftinfo](https://core.telegram.org/bots/api/types/giftinfo.md) |
| type | `UniqueGiftInfo` | 9.0 | [uniquegiftinfo](https://core.telegram.org/bots/api/types/uniquegiftinfo.md) |
| type | `OwnedGift` | unresolved from changelog | [ownedgift](https://core.telegram.org/bots/api/types/ownedgift.md) |
| type | `OwnedGiftRegular` | 9.0 | [ownedgiftregular](https://core.telegram.org/bots/api/types/ownedgiftregular.md) |
| type | `OwnedGiftUnique` | 9.0 | [ownedgiftunique](https://core.telegram.org/bots/api/types/ownedgiftunique.md) |
| type | `OwnedGifts` | 9.0 | [ownedgifts](https://core.telegram.org/bots/api/types/ownedgifts.md) |
| type | `BotAccessSettings` | 10.0 | [botaccesssettings](https://core.telegram.org/bots/api/types/botaccesssettings.md) |
| type | `AcceptedGiftTypes` | 9.0 | [acceptedgifttypes](https://core.telegram.org/bots/api/types/acceptedgifttypes.md) |
| type | `StarAmount` | 9.0 | [staramount](https://core.telegram.org/bots/api/types/staramount.md) |
| type | `BotCommandScope` | 5.3 | [botcommandscope](https://core.telegram.org/bots/api/types/botcommandscope.md) |
| type | `BotCommandScopeDefault` | unresolved from changelog | [botcommandscopedefault](https://core.telegram.org/bots/api/types/botcommandscopedefault.md) |
| type | `BotCommandScopeAllPrivateChats` | unresolved from changelog | [botcommandscopeallprivatechats](https://core.telegram.org/bots/api/types/botcommandscopeallprivatechats.md) |
| type | `BotCommandScopeAllGroupChats` | unresolved from changelog | [botcommandscopeallgroupchats](https://core.telegram.org/bots/api/types/botcommandscopeallgroupchats.md) |
| type | `BotCommandScopeAllChatAdministrators` | unresolved from changelog | [botcommandscopeallchatadministrators](https://core.telegram.org/bots/api/types/botcommandscopeallchatadministrators.md) |
| type | `BotCommandScopeChat` | unresolved from changelog | [botcommandscopechat](https://core.telegram.org/bots/api/types/botcommandscopechat.md) |
| type | `BotCommandScopeChatAdministrators` | unresolved from changelog | [botcommandscopechatadministrators](https://core.telegram.org/bots/api/types/botcommandscopechatadministrators.md) |
| type | `BotCommandScopeChatMember` | unresolved from changelog | [botcommandscopechatmember](https://core.telegram.org/bots/api/types/botcommandscopechatmember.md) |
| type | `BotName` | unresolved from changelog | [botname](https://core.telegram.org/bots/api/types/botname.md) |
| type | `BotDescription` | unresolved from changelog | [botdescription](https://core.telegram.org/bots/api/types/botdescription.md) |
| type | `BotShortDescription` | unresolved from changelog | [botshortdescription](https://core.telegram.org/bots/api/types/botshortdescription.md) |
| type | `MenuButton` | 6.0 | [menubutton](https://core.telegram.org/bots/api/types/menubutton.md) |
| type | `MenuButtonCommands` | unresolved from changelog | [menubuttoncommands](https://core.telegram.org/bots/api/types/menubuttoncommands.md) |
| type | `MenuButtonWebApp` | unresolved from changelog | [menubuttonwebapp](https://core.telegram.org/bots/api/types/menubuttonwebapp.md) |
| type | `MenuButtonDefault` | unresolved from changelog | [menubuttondefault](https://core.telegram.org/bots/api/types/menubuttondefault.md) |
| type | `ChatBoostSource` | unresolved from changelog | [chatboostsource](https://core.telegram.org/bots/api/types/chatboostsource.md) |
| type | `ChatBoostSourcePremium` | 7.0 | [chatboostsourcepremium](https://core.telegram.org/bots/api/types/chatboostsourcepremium.md) |
| type | `ChatBoostSourceGiftCode` | 7.0 | [chatboostsourcegiftcode](https://core.telegram.org/bots/api/types/chatboostsourcegiftcode.md) |
| type | `ChatBoostSourceGiveaway` | 7.0 | [chatboostsourcegiveaway](https://core.telegram.org/bots/api/types/chatboostsourcegiveaway.md) |
| type | `ChatBoost` | unresolved from changelog | [chatboost](https://core.telegram.org/bots/api/types/chatboost.md) |
| type | `ChatBoostUpdated` | 7.0 | [chatboostupdated](https://core.telegram.org/bots/api/types/chatboostupdated.md) |
| type | `ChatBoostRemoved` | 7.0 | [chatboostremoved](https://core.telegram.org/bots/api/types/chatboostremoved.md) |
| type | `ChatOwnerLeft` | 9.4 | [chatownerleft](https://core.telegram.org/bots/api/types/chatownerleft.md) |
| type | `ChatOwnerChanged` | 9.4 | [chatownerchanged](https://core.telegram.org/bots/api/types/chatownerchanged.md) |
| type | `UserChatBoosts` | unresolved from changelog | [userchatboosts](https://core.telegram.org/bots/api/types/userchatboosts.md) |
| type | `BusinessBotRights` | 9.0 | [businessbotrights](https://core.telegram.org/bots/api/types/businessbotrights.md) |
| type | `BusinessConnection` | 7.2 | [businessconnection](https://core.telegram.org/bots/api/types/businessconnection.md) |
| type | `BusinessMessagesDeleted` | 7.2 | [businessmessagesdeleted](https://core.telegram.org/bots/api/types/businessmessagesdeleted.md) |
| type | `SentWebAppMessage` | 6.0 | [sentwebappmessage](https://core.telegram.org/bots/api/types/sentwebappmessage.md) |
| type | `SentGuestMessage` | 10.0 | [sentguestmessage](https://core.telegram.org/bots/api/types/sentguestmessage.md) |
| type | `PreparedInlineMessage` | 8.0 | [preparedinlinemessage](https://core.telegram.org/bots/api/types/preparedinlinemessage.md) |
| type | `PreparedKeyboardButton` | 9.6 | [preparedkeyboardbutton](https://core.telegram.org/bots/api/types/preparedkeyboardbutton.md) |
| type | `InputMedia` | unresolved from changelog | [inputmedia](https://core.telegram.org/bots/api/types/inputmedia.md) |
| type | `InputMediaAnimation` | 4.0 | [inputmediaanimation](https://core.telegram.org/bots/api/types/inputmediaanimation.md) |
| type | `InputMediaAudio` | 4.0 | [inputmediaaudio](https://core.telegram.org/bots/api/types/inputmediaaudio.md) |
| type | `InputMediaDocument` | 4.0 | [inputmediadocument](https://core.telegram.org/bots/api/types/inputmediadocument.md) |
| type | `InputMediaLink` | 10.1 | [inputmedialink](https://core.telegram.org/bots/api/types/inputmedialink.md) |
| type | `InputMediaLivePhoto` | 10.0 | [inputmedialivephoto](https://core.telegram.org/bots/api/types/inputmedialivephoto.md) |
| type | `InputMediaLocation` | 10.0 | [inputmedialocation](https://core.telegram.org/bots/api/types/inputmedialocation.md) |
| type | `InputMediaPhoto` | unresolved from changelog | [inputmediaphoto](https://core.telegram.org/bots/api/types/inputmediaphoto.md) |
| type | `InputMediaSticker` | 10.0 | [inputmediasticker](https://core.telegram.org/bots/api/types/inputmediasticker.md) |
| type | `InputMediaVenue` | 10.0 | [inputmediavenue](https://core.telegram.org/bots/api/types/inputmediavenue.md) |
| type | `InputMediaVideo` | unresolved from changelog | [inputmediavideo](https://core.telegram.org/bots/api/types/inputmediavideo.md) |
| type | `InputMediaVoiceNote` | 10.2 | [inputmediavoicenote](https://core.telegram.org/bots/api/types/inputmediavoicenote.md) |
| type | `InputFile` | unresolved from changelog | [inputfile](https://core.telegram.org/bots/api/types/inputfile.md) |
| type | `InputPaidMedia` | 7.6 | [inputpaidmedia](https://core.telegram.org/bots/api/types/inputpaidmedia.md) |
| type | `InputPaidMediaLivePhoto` | 10.0 | [inputpaidmedialivephoto](https://core.telegram.org/bots/api/types/inputpaidmedialivephoto.md) |
| type | `InputPaidMediaPhoto` | 7.6 | [inputpaidmediaphoto](https://core.telegram.org/bots/api/types/inputpaidmediaphoto.md) |
| type | `InputPaidMediaVideo` | 7.6 | [inputpaidmediavideo](https://core.telegram.org/bots/api/types/inputpaidmediavideo.md) |
| type | `InputProfilePhoto` | 9.0 | [inputprofilephoto](https://core.telegram.org/bots/api/types/inputprofilephoto.md) |
| type | `InputProfilePhotoStatic` | unresolved from changelog | [inputprofilephotostatic](https://core.telegram.org/bots/api/types/inputprofilephotostatic.md) |
| type | `InputProfilePhotoAnimated` | unresolved from changelog | [inputprofilephotoanimated](https://core.telegram.org/bots/api/types/inputprofilephotoanimated.md) |
| type | `InputStoryContent` | unresolved from changelog | [inputstorycontent](https://core.telegram.org/bots/api/types/inputstorycontent.md) |
| type | `InputStoryContentPhoto` | 9.0 | [inputstorycontentphoto](https://core.telegram.org/bots/api/types/inputstorycontentphoto.md) |
| type | `InputStoryContentVideo` | 9.0 | [inputstorycontentvideo](https://core.telegram.org/bots/api/types/inputstorycontentvideo.md) |
| type | `Sticker` | unresolved from changelog | [sticker](https://core.telegram.org/bots/api/types/sticker.md) |
| type | `StickerSet` | 3.2 | [stickerset](https://core.telegram.org/bots/api/types/stickerset.md) |
| type | `MaskPosition` | 3.2 | [maskposition](https://core.telegram.org/bots/api/types/maskposition.md) |
| type | `InputSticker` | unresolved from changelog | [inputsticker](https://core.telegram.org/bots/api/types/inputsticker.md) |
| type | `InlineQuery` | unresolved from changelog | [inlinequery](https://core.telegram.org/bots/api/types/inlinequery.md) |
| type | `InlineQueryResultsButton` | unresolved from changelog | [inlinequeryresultsbutton](https://core.telegram.org/bots/api/types/inlinequeryresultsbutton.md) |
| type | `InlineQueryResult` | unresolved from changelog | [inlinequeryresult](https://core.telegram.org/bots/api/types/inlinequeryresult.md) |
| type | `InlineQueryResultArticle` | unresolved from changelog | [inlinequeryresultarticle](https://core.telegram.org/bots/api/types/inlinequeryresultarticle.md) |
| type | `InlineQueryResultPhoto` | unresolved from changelog | [inlinequeryresultphoto](https://core.telegram.org/bots/api/types/inlinequeryresultphoto.md) |
| type | `InlineQueryResultGif` | unresolved from changelog | [inlinequeryresultgif](https://core.telegram.org/bots/api/types/inlinequeryresultgif.md) |
| type | `InlineQueryResultMpeg4Gif` | unresolved from changelog | [inlinequeryresultmpeg4gif](https://core.telegram.org/bots/api/types/inlinequeryresultmpeg4gif.md) |
| type | `InlineQueryResultVideo` | unresolved from changelog | [inlinequeryresultvideo](https://core.telegram.org/bots/api/types/inlinequeryresultvideo.md) |
| type | `InlineQueryResultAudio` | unresolved from changelog | [inlinequeryresultaudio](https://core.telegram.org/bots/api/types/inlinequeryresultaudio.md) |
| type | `InlineQueryResultVoice` | unresolved from changelog | [inlinequeryresultvoice](https://core.telegram.org/bots/api/types/inlinequeryresultvoice.md) |
| type | `InlineQueryResultDocument` | unresolved from changelog | [inlinequeryresultdocument](https://core.telegram.org/bots/api/types/inlinequeryresultdocument.md) |
| type | `InlineQueryResultLocation` | unresolved from changelog | [inlinequeryresultlocation](https://core.telegram.org/bots/api/types/inlinequeryresultlocation.md) |
| type | `InlineQueryResultVenue` | unresolved from changelog | [inlinequeryresultvenue](https://core.telegram.org/bots/api/types/inlinequeryresultvenue.md) |
| type | `InlineQueryResultContact` | unresolved from changelog | [inlinequeryresultcontact](https://core.telegram.org/bots/api/types/inlinequeryresultcontact.md) |
| type | `InlineQueryResultCachedPhoto` | unresolved from changelog | [inlinequeryresultcachedphoto](https://core.telegram.org/bots/api/types/inlinequeryresultcachedphoto.md) |
| type | `InlineQueryResultCachedGif` | unresolved from changelog | [inlinequeryresultcachedgif](https://core.telegram.org/bots/api/types/inlinequeryresultcachedgif.md) |
| type | `InlineQueryResultCachedMpeg4Gif` | unresolved from changelog | [inlinequeryresultcachedmpeg4gif](https://core.telegram.org/bots/api/types/inlinequeryresultcachedmpeg4gif.md) |
| type | `InlineQueryResultCachedSticker` | unresolved from changelog | [inlinequeryresultcachedsticker](https://core.telegram.org/bots/api/types/inlinequeryresultcachedsticker.md) |
| type | `InlineQueryResultCachedDocument` | unresolved from changelog | [inlinequeryresultcacheddocument](https://core.telegram.org/bots/api/types/inlinequeryresultcacheddocument.md) |
| type | `InlineQueryResultCachedVideo` | unresolved from changelog | [inlinequeryresultcachedvideo](https://core.telegram.org/bots/api/types/inlinequeryresultcachedvideo.md) |
| type | `InlineQueryResultCachedVoice` | unresolved from changelog | [inlinequeryresultcachedvoice](https://core.telegram.org/bots/api/types/inlinequeryresultcachedvoice.md) |
| type | `InlineQueryResultCachedAudio` | unresolved from changelog | [inlinequeryresultcachedaudio](https://core.telegram.org/bots/api/types/inlinequeryresultcachedaudio.md) |
| type | `InputMessageContent` | unresolved from changelog | [inputmessagecontent](https://core.telegram.org/bots/api/types/inputmessagecontent.md) |
| type | `InputTextMessageContent` | unresolved from changelog | [inputtextmessagecontent](https://core.telegram.org/bots/api/types/inputtextmessagecontent.md) |
| type | `InputRichMessageContent` | 10.1 | [inputrichmessagecontent](https://core.telegram.org/bots/api/types/inputrichmessagecontent.md) |
| type | `InputLocationMessageContent` | unresolved from changelog | [inputlocationmessagecontent](https://core.telegram.org/bots/api/types/inputlocationmessagecontent.md) |
| type | `InputVenueMessageContent` | unresolved from changelog | [inputvenuemessagecontent](https://core.telegram.org/bots/api/types/inputvenuemessagecontent.md) |
| type | `InputContactMessageContent` | unresolved from changelog | [inputcontactmessagecontent](https://core.telegram.org/bots/api/types/inputcontactmessagecontent.md) |
| type | `InputInvoiceMessageContent` | 5.2 | [inputinvoicemessagecontent](https://core.telegram.org/bots/api/types/inputinvoicemessagecontent.md) |
| type | `InputWidgetMessageContent` | 10.4 | [inputwidgetmessagecontent](https://core.telegram.org/bots/api/types/inputwidgetmessagecontent.md) |
| type | `InputSharedWidgetMessageContent` | 10.4 | [inputsharedwidgetmessagecontent](https://core.telegram.org/bots/api/types/inputsharedwidgetmessagecontent.md) |
| type | `ChosenInlineResult` | unresolved from changelog | [choseninlineresult](https://core.telegram.org/bots/api/types/choseninlineresult.md) |
| type | `LabeledPrice` | unresolved from changelog | [labeledprice](https://core.telegram.org/bots/api/types/labeledprice.md) |
| type | `Invoice` | unresolved from changelog | [invoice](https://core.telegram.org/bots/api/types/invoice.md) |
| type | `ShippingAddress` | unresolved from changelog | [shippingaddress](https://core.telegram.org/bots/api/types/shippingaddress.md) |
| type | `OrderInfo` | unresolved from changelog | [orderinfo](https://core.telegram.org/bots/api/types/orderinfo.md) |
| type | `ShippingOption` | unresolved from changelog | [shippingoption](https://core.telegram.org/bots/api/types/shippingoption.md) |
| type | `SuccessfulPayment` | unresolved from changelog | [successfulpayment](https://core.telegram.org/bots/api/types/successfulpayment.md) |
| type | `RefundedPayment` | 7.7 | [refundedpayment](https://core.telegram.org/bots/api/types/refundedpayment.md) |
| type | `ShippingQuery` | unresolved from changelog | [shippingquery](https://core.telegram.org/bots/api/types/shippingquery.md) |
| type | `PreCheckoutQuery` | unresolved from changelog | [precheckoutquery](https://core.telegram.org/bots/api/types/precheckoutquery.md) |
| type | `PaidMediaPurchased` | 7.10 | [paidmediapurchased](https://core.telegram.org/bots/api/types/paidmediapurchased.md) |
| type | `RevenueWithdrawalState` | 7.5 | [revenuewithdrawalstate](https://core.telegram.org/bots/api/types/revenuewithdrawalstate.md) |
| type | `RevenueWithdrawalStatePending` | unresolved from changelog | [revenuewithdrawalstatepending](https://core.telegram.org/bots/api/types/revenuewithdrawalstatepending.md) |
| type | `RevenueWithdrawalStateSucceeded` | unresolved from changelog | [revenuewithdrawalstatesucceeded](https://core.telegram.org/bots/api/types/revenuewithdrawalstatesucceeded.md) |
| type | `RevenueWithdrawalStateFailed` | unresolved from changelog | [revenuewithdrawalstatefailed](https://core.telegram.org/bots/api/types/revenuewithdrawalstatefailed.md) |
| type | `AffiliateInfo` | 8.1 | [affiliateinfo](https://core.telegram.org/bots/api/types/affiliateinfo.md) |
| type | `TransactionPartner` | 7.5 | [transactionpartner](https://core.telegram.org/bots/api/types/transactionpartner.md) |
| type | `TransactionPartnerUser` | unresolved from changelog | [transactionpartneruser](https://core.telegram.org/bots/api/types/transactionpartneruser.md) |
| type | `TransactionPartnerChat` | 8.3 | [transactionpartnerchat](https://core.telegram.org/bots/api/types/transactionpartnerchat.md) |
| type | `TransactionPartnerAffiliateProgram` | 8.1 | [transactionpartneraffiliateprogram](https://core.telegram.org/bots/api/types/transactionpartneraffiliateprogram.md) |
| type | `TransactionPartnerFragment` | unresolved from changelog | [transactionpartnerfragment](https://core.telegram.org/bots/api/types/transactionpartnerfragment.md) |
| type | `TransactionPartnerTelegramAds` | 7.6 | [transactionpartnertelegramads](https://core.telegram.org/bots/api/types/transactionpartnertelegramads.md) |
| type | `TransactionPartnerTelegramApi` | 7.11 | [transactionpartnertelegramapi](https://core.telegram.org/bots/api/types/transactionpartnertelegramapi.md) |
| type | `TransactionPartnerOther` | unresolved from changelog | [transactionpartnerother](https://core.telegram.org/bots/api/types/transactionpartnerother.md) |
| type | `StarTransaction` | 7.5 | [startransaction](https://core.telegram.org/bots/api/types/startransaction.md) |
| type | `StarTransactions` | 7.5 | [startransactions](https://core.telegram.org/bots/api/types/startransactions.md) |
| type | `PassportData` | unresolved from changelog | [passportdata](https://core.telegram.org/bots/api/types/passportdata.md) |
| type | `PassportFile` | unresolved from changelog | [passportfile](https://core.telegram.org/bots/api/types/passportfile.md) |
| type | `EncryptedPassportElement` | unresolved from changelog | [encryptedpassportelement](https://core.telegram.org/bots/api/types/encryptedpassportelement.md) |
| type | `EncryptedCredentials` | unresolved from changelog | [encryptedcredentials](https://core.telegram.org/bots/api/types/encryptedcredentials.md) |
| type | `PassportElementError` | unresolved from changelog | [passportelementerror](https://core.telegram.org/bots/api/types/passportelementerror.md) |
| type | `PassportElementErrorDataField` | unresolved from changelog | [passportelementerrordatafield](https://core.telegram.org/bots/api/types/passportelementerrordatafield.md) |
| type | `PassportElementErrorFrontSide` | unresolved from changelog | [passportelementerrorfrontside](https://core.telegram.org/bots/api/types/passportelementerrorfrontside.md) |
| type | `PassportElementErrorReverseSide` | unresolved from changelog | [passportelementerrorreverseside](https://core.telegram.org/bots/api/types/passportelementerrorreverseside.md) |
| type | `PassportElementErrorSelfie` | unresolved from changelog | [passportelementerrorselfie](https://core.telegram.org/bots/api/types/passportelementerrorselfie.md) |
| type | `PassportElementErrorFile` | unresolved from changelog | [passportelementerrorfile](https://core.telegram.org/bots/api/types/passportelementerrorfile.md) |
| type | `PassportElementErrorFiles` | unresolved from changelog | [passportelementerrorfiles](https://core.telegram.org/bots/api/types/passportelementerrorfiles.md) |
| type | `PassportElementErrorTranslationFile` | 4.1 | [passportelementerrortranslationfile](https://core.telegram.org/bots/api/types/passportelementerrortranslationfile.md) |
| type | `PassportElementErrorTranslationFiles` | unresolved from changelog | [passportelementerrortranslationfiles](https://core.telegram.org/bots/api/types/passportelementerrortranslationfiles.md) |
| type | `PassportElementErrorUnspecified` | 4.1 | [passportelementerrorunspecified](https://core.telegram.org/bots/api/types/passportelementerrorunspecified.md) |
| type | `CallbackGame` | 2.2 | [callbackgame](https://core.telegram.org/bots/api/types/callbackgame.md) |
| type | `GameHighScore` | unresolved from changelog | [gamehighscore](https://core.telegram.org/bots/api/types/gamehighscore.md) |
| type | `InputRichMessage` | 10.1 | [inputrichmessage](https://core.telegram.org/bots/api/types/inputrichmessage.md) |
| type | `InputRichBlock` | unresolved from changelog | [inputrichblock](https://core.telegram.org/bots/api/types/inputrichblock.md) |
| type | `RichMessage` | 10.1 | [richmessage](https://core.telegram.org/bots/api/types/richmessage.md) |
| type | `InputRichMessageMedia` | 10.2 | [inputrichmessagemedia](https://core.telegram.org/bots/api/types/inputrichmessagemedia.md) |
| type | `RichMessageButton` | 10.3 | [richmessagebutton](https://core.telegram.org/bots/api/types/richmessagebutton.md) |
| type | `RichText` | 10.1 | [richtext](https://core.telegram.org/bots/api/types/richtext.md) |
| type | `RichTextBold` | 10.1 | [richtextbold](https://core.telegram.org/bots/api/types/richtextbold.md) |
| type | `RichTextItalic` | 10.1 | [richtextitalic](https://core.telegram.org/bots/api/types/richtextitalic.md) |
| type | `RichTextUnderline` | 10.1 | [richtextunderline](https://core.telegram.org/bots/api/types/richtextunderline.md) |
| type | `RichTextStrikethrough` | 10.1 | [richtextstrikethrough](https://core.telegram.org/bots/api/types/richtextstrikethrough.md) |
| type | `RichTextSpoiler` | 10.1 | [richtextspoiler](https://core.telegram.org/bots/api/types/richtextspoiler.md) |
| type | `RichTextDateTime` | 10.1 | [richtextdatetime](https://core.telegram.org/bots/api/types/richtextdatetime.md) |
| type | `RichTextTextMention` | 10.1 | [richtexttextmention](https://core.telegram.org/bots/api/types/richtexttextmention.md) |
| type | `RichTextSubscript` | 10.1 | [richtextsubscript](https://core.telegram.org/bots/api/types/richtextsubscript.md) |
| type | `RichTextSuperscript` | 10.1 | [richtextsuperscript](https://core.telegram.org/bots/api/types/richtextsuperscript.md) |
| type | `RichTextMarked` | 10.1 | [richtextmarked](https://core.telegram.org/bots/api/types/richtextmarked.md) |
| type | `RichTextCode` | 10.1 | [richtextcode](https://core.telegram.org/bots/api/types/richtextcode.md) |
| type | `RichTextCustomEmoji` | 10.1 | [richtextcustomemoji](https://core.telegram.org/bots/api/types/richtextcustomemoji.md) |
| type | `RichTextMathematicalExpression` | 10.1 | [richtextmathematicalexpression](https://core.telegram.org/bots/api/types/richtextmathematicalexpression.md) |
| type | `RichTextUrl` | 10.1 | [richtexturl](https://core.telegram.org/bots/api/types/richtexturl.md) |
| type | `RichTextEmailAddress` | 10.1 | [richtextemailaddress](https://core.telegram.org/bots/api/types/richtextemailaddress.md) |
| type | `RichTextPhoneNumber` | 10.1 | [richtextphonenumber](https://core.telegram.org/bots/api/types/richtextphonenumber.md) |
| type | `RichTextBankCardNumber` | 10.1 | [richtextbankcardnumber](https://core.telegram.org/bots/api/types/richtextbankcardnumber.md) |
| type | `RichTextTonAddress` | 10.4 | [richtexttonaddress](https://core.telegram.org/bots/api/types/richtexttonaddress.md) |
| type | `RichTextMention` | 10.1 | [richtextmention](https://core.telegram.org/bots/api/types/richtextmention.md) |
| type | `RichTextHashtag` | 10.1 | [richtexthashtag](https://core.telegram.org/bots/api/types/richtexthashtag.md) |
| type | `RichTextCashtag` | 10.1 | [richtextcashtag](https://core.telegram.org/bots/api/types/richtextcashtag.md) |
| type | `RichTextBotCommand` | 10.1 | [richtextbotcommand](https://core.telegram.org/bots/api/types/richtextbotcommand.md) |
| type | `RichTextButton` | 10.3 | [richtextbutton](https://core.telegram.org/bots/api/types/richtextbutton.md) |
| type | `RichTextAnchor` | 10.1 | [richtextanchor](https://core.telegram.org/bots/api/types/richtextanchor.md) |
| type | `RichTextAnchorLink` | 10.1 | [richtextanchorlink](https://core.telegram.org/bots/api/types/richtextanchorlink.md) |
| type | `RichTextReference` | 10.1 | [richtextreference](https://core.telegram.org/bots/api/types/richtextreference.md) |
| type | `RichTextReferenceLink` | 10.1 | [richtextreferencelink](https://core.telegram.org/bots/api/types/richtextreferencelink.md) |
| type | `RichBlockCaption` | 10.1 | [richblockcaption](https://core.telegram.org/bots/api/types/richblockcaption.md) |
| type | `RichBlockTableCell` | 10.1 | [richblocktablecell](https://core.telegram.org/bots/api/types/richblocktablecell.md) |
| type | `RichBlockListItem` | 10.1 | [richblocklistitem](https://core.telegram.org/bots/api/types/richblocklistitem.md) |
| type | `RichBlock` | 10.1 | [richblock](https://core.telegram.org/bots/api/types/richblock.md) |
| type | `RichBlockParagraph` | 10.1 | [richblockparagraph](https://core.telegram.org/bots/api/types/richblockparagraph.md) |
| type | `RichBlockSectionHeading` | 10.1 | [richblocksectionheading](https://core.telegram.org/bots/api/types/richblocksectionheading.md) |
| type | `RichBlockPreformatted` | 10.1 | [richblockpreformatted](https://core.telegram.org/bots/api/types/richblockpreformatted.md) |
| type | `RichBlockFooter` | 10.1 | [richblockfooter](https://core.telegram.org/bots/api/types/richblockfooter.md) |
| type | `RichBlockDivider` | 10.1 | [richblockdivider](https://core.telegram.org/bots/api/types/richblockdivider.md) |
| type | `RichBlockMathematicalExpression` | 10.1 | [richblockmathematicalexpression](https://core.telegram.org/bots/api/types/richblockmathematicalexpression.md) |
| type | `RichBlockAnchor` | 10.1 | [richblockanchor](https://core.telegram.org/bots/api/types/richblockanchor.md) |
| type | `RichBlockList` | 10.1 | [richblocklist](https://core.telegram.org/bots/api/types/richblocklist.md) |
| type | `RichBlockBlockQuotation` | 10.1 | [richblockblockquotation](https://core.telegram.org/bots/api/types/richblockblockquotation.md) |
| type | `RichBlockExpandableBlockQuotation` | 10.3 | [richblockexpandableblockquotation](https://core.telegram.org/bots/api/types/richblockexpandableblockquotation.md) |
| type | `RichBlockPullQuotation` | 10.1 | [richblockpullquotation](https://core.telegram.org/bots/api/types/richblockpullquotation.md) |
| type | `RichBlockCollage` | 10.1 | [richblockcollage](https://core.telegram.org/bots/api/types/richblockcollage.md) |
| type | `RichBlockSlideshow` | 10.1 | [richblockslideshow](https://core.telegram.org/bots/api/types/richblockslideshow.md) |
| type | `RichBlockTable` | 10.1 | [richblocktable](https://core.telegram.org/bots/api/types/richblocktable.md) |
| type | `RichBlockDetails` | 10.1 | [richblockdetails](https://core.telegram.org/bots/api/types/richblockdetails.md) |
| type | `RichBlockMap` | 10.1 | [richblockmap](https://core.telegram.org/bots/api/types/richblockmap.md) |
| type | `RichBlockButtons` | 10.3 | [richblockbuttons](https://core.telegram.org/bots/api/types/richblockbuttons.md) |
| type | `RichBlockAnimation` | 10.1 | [richblockanimation](https://core.telegram.org/bots/api/types/richblockanimation.md) |
| type | `RichBlockAudio` | 10.1 | [richblockaudio](https://core.telegram.org/bots/api/types/richblockaudio.md) |
| type | `RichBlockDocument` | 10.3 | [richblockdocument](https://core.telegram.org/bots/api/types/richblockdocument.md) |
| type | `RichBlockPhoto` | 10.1 | [richblockphoto](https://core.telegram.org/bots/api/types/richblockphoto.md) |
| type | `RichBlockVideo` | 10.1 | [richblockvideo](https://core.telegram.org/bots/api/types/richblockvideo.md) |
| type | `RichBlockVoiceNote` | 10.1 | [richblockvoicenote](https://core.telegram.org/bots/api/types/richblockvoicenote.md) |
| type | `RichBlockThinking` | 10.1 | [richblockthinking](https://core.telegram.org/bots/api/types/richblockthinking.md) |
| type | `InputRichBlockListItem` | 10.2 | [inputrichblocklistitem](https://core.telegram.org/bots/api/types/inputrichblocklistitem.md) |
| type | `InputRichBlockParagraph` | 10.2 | [inputrichblockparagraph](https://core.telegram.org/bots/api/types/inputrichblockparagraph.md) |
| type | `InputRichBlockSectionHeading` | 10.2 | [inputrichblocksectionheading](https://core.telegram.org/bots/api/types/inputrichblocksectionheading.md) |
| type | `InputRichBlockPreformatted` | 10.2 | [inputrichblockpreformatted](https://core.telegram.org/bots/api/types/inputrichblockpreformatted.md) |
| type | `InputRichBlockFooter` | 10.2 | [inputrichblockfooter](https://core.telegram.org/bots/api/types/inputrichblockfooter.md) |
| type | `InputRichBlockDivider` | 10.2 | [inputrichblockdivider](https://core.telegram.org/bots/api/types/inputrichblockdivider.md) |
| type | `InputRichBlockMathematicalExpression` | 10.2 | [inputrichblockmathematicalexpression](https://core.telegram.org/bots/api/types/inputrichblockmathematicalexpression.md) |
| type | `InputRichBlockAnchor` | 10.2 | [inputrichblockanchor](https://core.telegram.org/bots/api/types/inputrichblockanchor.md) |
| type | `InputRichBlockList` | 10.2 | [inputrichblocklist](https://core.telegram.org/bots/api/types/inputrichblocklist.md) |
| type | `InputRichBlockBlockQuotation` | 10.2 | [inputrichblockblockquotation](https://core.telegram.org/bots/api/types/inputrichblockblockquotation.md) |
| type | `InputRichBlockExpandableBlockQuotation` | 10.3 | [inputrichblockexpandableblockquotation](https://core.telegram.org/bots/api/types/inputrichblockexpandableblockquotation.md) |
| type | `InputRichBlockPullQuotation` | 10.2 | [inputrichblockpullquotation](https://core.telegram.org/bots/api/types/inputrichblockpullquotation.md) |
| type | `InputRichBlockCollage` | 10.2 | [inputrichblockcollage](https://core.telegram.org/bots/api/types/inputrichblockcollage.md) |
| type | `InputRichBlockSlideshow` | 10.2 | [inputrichblockslideshow](https://core.telegram.org/bots/api/types/inputrichblockslideshow.md) |
| type | `InputRichBlockTable` | 10.2 | [inputrichblocktable](https://core.telegram.org/bots/api/types/inputrichblocktable.md) |
| type | `InputRichBlockDetails` | 10.2 | [inputrichblockdetails](https://core.telegram.org/bots/api/types/inputrichblockdetails.md) |
| type | `InputRichBlockMap` | 10.2 | [inputrichblockmap](https://core.telegram.org/bots/api/types/inputrichblockmap.md) |
| type | `InputRichBlockButtons` | 10.3 | [inputrichblockbuttons](https://core.telegram.org/bots/api/types/inputrichblockbuttons.md) |
| type | `InputRichBlockAnimation` | 10.2 | [inputrichblockanimation](https://core.telegram.org/bots/api/types/inputrichblockanimation.md) |
| type | `InputRichBlockAudio` | 10.2 | [inputrichblockaudio](https://core.telegram.org/bots/api/types/inputrichblockaudio.md) |
| type | `InputRichBlockDocument` | 10.3 | [inputrichblockdocument](https://core.telegram.org/bots/api/types/inputrichblockdocument.md) |
| type | `InputRichBlockPhoto` | 10.2 | [inputrichblockphoto](https://core.telegram.org/bots/api/types/inputrichblockphoto.md) |
| type | `InputRichBlockVideo` | 10.2 | [inputrichblockvideo](https://core.telegram.org/bots/api/types/inputrichblockvideo.md) |
| type | `InputRichBlockVoiceNote` | 10.2 | [inputrichblockvoicenote](https://core.telegram.org/bots/api/types/inputrichblockvoicenote.md) |
| type | `InputRichBlockThinking` | 10.2 | [inputrichblockthinking](https://core.telegram.org/bots/api/types/inputrichblockthinking.md) |
| update_field | `update_id` | unresolved from changelog | [update_id](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `message` | unresolved from changelog | [message](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `edited_message` | 2.1 | [edited_message](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `channel_post` | 2.3 | [channel_post](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `edited_channel_post` | 2.3 | [edited_channel_post](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `business_connection` | 7.2 | [business_connection](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `business_message` | 7.2 | [business_message](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `edited_business_message` | 7.2 | [edited_business_message](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `deleted_business_messages` | 7.2 | [deleted_business_messages](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `guest_message` | 10.0 | [guest_message](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `message_reaction` | 7.0 | [message_reaction](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `message_reaction_count` | 7.0 | [message_reaction_count](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `inline_query` | unresolved from changelog | [inline_query](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `chosen_inline_result` | unresolved from changelog | [chosen_inline_result](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `callback_query` | 2.0 | [callback_query](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `widget_query` | 10.4 | [widget_query](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `shared_widget_query` | 10.4 | [shared_widget_query](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `shipping_query` | 3.0 | [shipping_query](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `pre_checkout_query` | 3.0 | [pre_checkout_query](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `purchased_paid_media` | 7.10 | [purchased_paid_media](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `poll` | 4.2 | [poll](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `poll_answer` | 4.6 | [poll_answer](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `my_chat_member` | 5.1 | [my_chat_member](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `chat_member` | 5.1 | [chat_member](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `chat_join_request` | 5.4 | [chat_join_request](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `chat_boost` | 7.0 | [chat_boost](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `removed_chat_boost` | 7.0 | [removed_chat_boost](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `managed_bot` | 9.6 | [managed_bot](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `subscription` | 10.2 | [subscription](https://core.telegram.org/bots/api/types/update.md) |
| update_field | `stopped_message_generation` | 10.3 | [stopped_message_generation](https://core.telegram.org/bots/api/types/update.md) |
