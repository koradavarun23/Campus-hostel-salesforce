import { LightningElement, api, wire, track } from 'lwc';
import { ShowToastEvent } from 'lightning/platformShowToastEvent';
import { refreshApex } from '@salesforce/apex';
import { notifyRecordUpdateAvailable } from 'lightning/uiRecordApi';
import getAvailableRooms from '@salesforce/apex/HostelRoomController.getAvailableRooms';
import allotRoomToRequest from '@salesforce/apex/HostelRoomController.allotRoomToRequest';

export default class AvailableRoomsFinder extends LightningElement {
    @api recordId;
    @track rooms = [];
    selectedTier = 'All';
    isLoading = true;
    isAllotting = false;
    errorMessage = '';
    wiredRoomsResult;

    get tierOptions() {
        return [
            { label: 'All Tiers', value: 'All' },
            { label: 'Standard', value: 'Standard' },
            { label: 'AC', value: 'AC' },
            { label: 'Accessible', value: 'Accessible' }
        ];
    }

    get hasRooms() {
        return !this.isLoading && !this.errorMessage && this.rooms && this.rooms.length > 0;
    }

    get isEmpty() {
        return !this.isLoading && !this.errorMessage && (!this.rooms || this.rooms.length === 0);
    }

    get strategyLabel() {
        return this.rooms && this.rooms.length > 0 ? this.rooms[0].strategyUsed : '';
    }

    get showStrategyBadge() {
        return Boolean(this.recordId && this.strategyLabel);
    }

    @wire(getAvailableRooms, { requestId: '$recordId', roomTierFilter: '$selectedTier' })
    wiredRooms(result) {
        this.wiredRoomsResult = result;
        this.isLoading = false;
        if (result.data) {
            this.rooms = result.data;
            this.errorMessage = '';
        } else if (result.error) {
            this.rooms = [];
            this.errorMessage = this.extractError(result.error);
        }
    }

    handleTierChange(event) {
        this.isLoading = true;
        this.selectedTier = event.detail.value;
    }

    async handleRefresh() {
        this.isLoading = true;
        try {
            await refreshApex(this.wiredRoomsResult);
            this.errorMessage = '';
        } catch (err) {
            this.errorMessage = this.extractError(err);
        } finally {
            this.isLoading = false;
        }
    }

    async handleAllot(event) {
        const roomId = event.currentTarget.dataset.roomId;
        const roomNumber = event.currentTarget.dataset.roomNumber;
        this.isAllotting = true;
        this.errorMessage = '';

        try {
            await allotRoomToRequest({ requestId: this.recordId, roomId });
            this.dispatchEvent(
                new ShowToastEvent({
                    title: 'Room Allotted',
                    message: `Successfully allotted room ${roomNumber}.`,
                    variant: 'success'
                })
            );
            await refreshApex(this.wiredRoomsResult);
            if (this.recordId) {
                await notifyRecordUpdateAvailable([{ recordId: this.recordId }]);
            }
        } catch (err) {
            const msg = this.extractError(err);
            this.errorMessage = msg;
            this.dispatchEvent(
                new ShowToastEvent({
                    title: 'Allotment Failed',
                    message: msg,
                    variant: 'error'
                })
            );
        } finally {
            this.isAllotting = false;
        }
    }

    extractError(error) {
        if (!error) {
            return 'An unexpected error occurred.';
        }
        if (error.body && error.body.message) {
            return error.body.message;
        }
        if (typeof error.message === 'string') {
            return error.message;
        }
        return 'Unable to load or allot rooms. Please try again.';
    }
}
